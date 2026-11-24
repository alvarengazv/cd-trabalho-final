"""Segmentos Strava da API: validação, recorte municipal e medida anualizada de uso.

Medida principal: tentativas por ano desde a criação do segmento
``effort_count / max(anos desde created_at, 1)``. Motivo (verificado nos 20 mil segmentos):
contagens acumuladas crescem com a idade do segmento (Spearman ~0,22) e esse viés quase
some após anualizar (~0,03). Atletas e tentativas têm Spearman ~0,97, então combinações
ponderadas (60/40, 50/50) ordenam os segmentos quase igual às tentativas sozinhas.
"""

from __future__ import annotations

import math

import pandas as pd
import shapely
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, box
from shapely.ops import transform, unary_union

from src.ingest.strava_api import decode_polyline

TO_UTM = Transformer.from_crs(4326, 31983, always_xy=True).transform
MIN_INSIDE_FRACTION = 0.9


def load_segments(
    csv_path, boundary_utm, snapshot_fallback="2026-11-13"
) -> tuple[pd.DataFrame, dict]:
    """Lê o CSV da coleta, aplica filtros auditados e devolve segmentos em EPSG:31983."""
    # Lê só as colunas necessárias: o CSV da API também traz dados de terceiros (Local Legend)
    # e estatísticas do dono do token, que nunca devem entrar na análise.
    cols = ["http_status", "api.id", "api.name", "api.activity_type", "api.effort_count",
            "api.athlete_count", "api.created_at", "api.map.polyline", "collected_at_utc"]
    raw = pd.read_csv(csv_path, low_memory=False, usecols=lambda c: c in cols)
    audit = {"ids": int(len(raw)), "http_nao_200": int((raw["http_status"] != 200).sum())}
    df = raw[raw["http_status"] == 200].copy()
    e, a = df["api.effort_count"], df["api.athlete_count"]
    bad = (e <= 0) | (a <= 0) | (e < a)
    audit["contagem_invalida"] = int(bad.sum())  # negativos ou tentativas < atletas
    df = df[~bad]
    records, skipped = [], {"polyline_invalida": 0, "fora_municipio": 0}
    shapely.prepare(boundary_utm)
    for row in df.to_dict("records"):
        try:
            line = transform(TO_UTM, LineString(decode_polyline(row["api.map.polyline"])))
        except (ValueError, TypeError):
            skipped["polyline_invalida"] += 1
            continue
        if boundary_utm.contains(line):  # teste rápido (polígono preparado) antes do recorte
            records.append((row, line, 1.0))
            continue
        inside = line.intersection(boundary_utm)
        if inside.geom_type == "GeometryCollection":  # descarta pontos de toque na divisa
            inside = unary_union([g for g in inside.geoms if "Line" in g.geom_type])
        fraction = inside.length / line.length if line.length else 0
        if fraction < MIN_INSIDE_FRACTION:
            skipped["fora_municipio"] += 1
            continue
        records.append((row, inside, fraction))
    audit.update(skipped)
    rows = []
    for d, geom, fraction in records:
        created = pd.to_datetime(d["api.created_at"], utc=True, errors="coerce")
        snap = pd.to_datetime(d.get("collected_at_utc") or snapshot_fallback, utc=True)
        years = max((snap - created).days / 365.25, 1.0) if pd.notna(created) else math.nan
        rows.append(
            {
                "id": int(d["api.id"]),
                "nome": d["api.name"],
                "modalidade": d["api.activity_type"],
                "tentativas": int(d["api.effort_count"]),
                "atletas": int(d["api.athlete_count"]),
                "criado_em": str(created.date()) if pd.notna(created) else None,
                "anos": round(years, 2),
                "comprimento_m": round(geom.length, 1),
                "fracao_no_municipio": round(fraction, 3),
                "geometry": geom,
            }
        )
    seg = pd.DataFrame(rows)
    seg["tentativas_ano"] = seg["tentativas"] / seg["anos"]
    seg["atletas_ano"] = seg["atletas"] / seg["anos"]
    audit["segmentos_validos"] = int(len(seg))
    audit["por_modalidade"] = seg["modalidade"].value_counts().to_dict()
    return seg, audit


def grid_exposure(seg: pd.DataFrame, cell_ids: list[str], size: int) -> pd.DataFrame:
    """Por célula e modalidade: nº de segmentos, km de traçado e máximo de tentativas/ano.

    O máximo (e não a soma) evita multiplicar a mesma passagem quando vários segmentos se
    sobrepõem no mesmo trecho (ex.: dezenas de segmentos na ciclovia do Rio Pinheiros).
    """
    boxes = []
    for cid in cell_ids:
        ix, iy = map(int, cid.split("_"))
        boxes.append(box(ix * size, iy * size, (ix + 1) * size, (iy + 1) * size))
    return polygon_exposure(seg, cell_ids, boxes)


def polygon_exposure(seg: pd.DataFrame, ids: list[str], polys: list) -> pd.DataFrame:
    """Mesma medida de ``grid_exposure`` para polígonos quaisquer (ex.: distritos), em EPSG:31983."""
    cell_ids, boxes = ids, polys
    tree = STRtree(boxes)
    out = {}
    for s in seg.itertuples(index=False):
        for k in tree.query(s.geometry, predicate="intersects"):
            length = s.geometry.intersection(boxes[k]).length
            if length < 1:
                continue
            key = (cell_ids[k], s.modalidade)
            cur = out.setdefault(key, {"segmentos": 0, "km": 0.0, "max_tentativas_ano": 0.0})
            cur["segmentos"] += 1
            cur["km"] += length / 1000
            cur["max_tentativas_ano"] = max(cur["max_tentativas_ano"], s.tentativas_ano)
    frame = pd.DataFrame([{"celula": c, "modalidade": m, **v} for (c, m), v in out.items()])
    return frame
