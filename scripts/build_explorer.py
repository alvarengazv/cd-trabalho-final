"""Executar da raiz: python -m scripts.build_explorer

Gera ``output/explorador/`` (aplicação web local) a partir de:
- ``data/interim/ssp/ssp_bo_2022_2026.parquet`` (scripts.build_bo_table);
- ``data/processed/strava/segmentos_busca_ampliada_api.csv`` (coleta da API);
- grades e distritos em ``data/processed/grades_crimes``.

Nenhum ponto ou identificador de BO sai do Python: só contagens agregadas por célula,
distrito, mês ou hora. A supressão de valores 1–2 é aplicada na interface DEPOIS dos
filtros, pois somar filtros pode recriar contagens pequenas. Dados e saída ficam locais
(``output/explorador/data`` é ignorado pelo Git).
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import mapping, shape
from shapely.ops import transform, unary_union

from src.analysis import taxonomy as tx
from src.analysis.strava import grid_exposure, load_segments, polygon_exposure

ROOT = Path(__file__).resolve().parents[1]
BO = ROOT / "data/interim/ssp/ssp_bo_2022_2026.parquet"
STRAVA = ROOT / "data/processed/strava/segmentos_busca_ampliada_api.csv"
GRIDS = ROOT / "data/processed/grades_crimes"
BOUNDARY = ROOT / "data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson"
TEMPLATE = ROOT / "src/viz/explorador"
OUT = ROOT / "output/explorador"
YEARS = [2022, 2023, 2024, 2025, 2026]
SIZES = [1000, 500]
TO_UTM = Transformer.from_crs(4326, 31983, always_xy=True).transform
TO_WGS = Transformer.from_crs(31983, 4326, always_xy=True).transform


def dump(name, obj):
    path = OUT / "data" / name
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return path.stat().st_size


def cube(frame: pd.DataFrame, key: str, index: dict) -> list[int]:
    """Lista achatada [unidade, ano, grupo, via, faixa, n] só com combinações não nulas."""
    groups = {g: i for i, g in enumerate(tx.GROUPS)}
    periods = {p: i for i, p in enumerate(tx.PERIODS)}
    f = frame[frame[key].isin(index)]
    agg = f.groupby([key, "ano", "grupo", "via_publica", "faixa"], observed=True).size()
    flat = []
    for (unit, year, group, via, faixa), n in agg.items():
        flat += [
            index[unit],
            YEARS.index(int(year)),
            groups[group],
            int(via),
            periods[faixa],
            int(n),
        ]
    return flat


def round_geom(geom, digits=5):
    def rnd(c):
        return [round(v, digits) for v in c] if isinstance(c[0], float) else [rnd(x) for x in c]

    if geom.geom_type == "GeometryCollection":  # resultado de make_valid: mantém só as áreas
        geom = unary_union([p for p in geom.geoms if p.geom_type in ("Polygon", "MultiPolygon")])
    g = mapping(geom)
    g["coordinates"] = rnd(g["coordinates"])
    return g


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def copy_app():
    """Copia HTML/CSS/JS e carimba versão nas referências (evita cache antigo no navegador)."""
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    for item in TEMPLATE.iterdir():
        shutil.copy2(item, OUT / item.name)
    index = OUT / "index.html"
    html = index.read_text(encoding="utf-8")
    for name in ("style.css", "app.js"):
        html = html.replace(f'"{name}"', f'"{name}?v={stamp}"')
    index.write_text(html, encoding="utf-8")


def encode_polyline(coords) -> str:
    """Codifica (lon, lat) no formato Google encoded polyline (precisão 1e-5)."""
    out, plat, plon = [], 0, 0
    for lon, lat in coords:
        ilat, ilon = round(lat * 1e5), round(lon * 1e5)
        for delta in (ilat - plat, ilon - plon):
            v = ~(delta << 1) if delta < 0 else delta << 1
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1F)) + 63))
                v >>= 5
            out.append(chr(v + 63))
        plat, plon = ilat, ilon
    return "".join(out)


def exposure_table(exp: pd.DataFrame) -> dict:
    """{unidade: [segmentos ciclismo, segmentos corrida, máx tent./ano ciclismo, máx corrida]}."""
    out = {}
    for row in exp.itertuples(index=False):
        cell = out.setdefault(row.celula, [0, 0, 0.0, 0.0])
        k = 0 if row.modalidade == "Ride" else 1
        cell[k] = row.segmentos
        cell[2 + k] = round(row.max_tentativas_ano, 1)
    return out


def cell_district(features, polys, names) -> list:
    """Distrito que contém o ponto representativo de cada célula (rótulo de leitura)."""
    tree = STRtree(polys)
    pts = [transform(TO_UTM, shape(f["geometry"]).representative_point()) for f in features]
    found = [None] * len(pts)
    for i_pt, i_poly in zip(*tree.query(pts, predicate="within")):
        found[i_pt] = names[i_poly]
    return found


def main():
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    copy_app()
    geo = json.loads(BOUNDARY.read_text(encoding="utf-8"))
    boundary = unary_union([shape(f["geometry"]) for f in geo.get("features", [geo])])
    boundary_utm = transform(TO_UTM, boundary)

    bo = pd.read_parquet(BO)
    bo = bo[bo["ano"].isin(YEARS) & bo["grupo"].notna()].copy()
    bo["ano"] = bo["ano"].astype(int)
    mapped = bo[bo["no_municipio"]].copy()
    meta = {
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "anos": YEARS,
        "ultimo_dia_2026": str(bo.loc[bo["ano"] == 2026, "data_fato"].max()),
        "grupos": [
            {"id": g, "rotulo": lab, "crime": crime} for g, (lab, crime) in tx.GROUPS.items()
        ],
        "faixas": tx.PERIODS,
        "tamanhos": SIZES,
        "arquivos": {},
    }

    # Séries mensais e qualidade: TODOS os BOs (com e sem coordenada), para ver a perda.
    groups = {g: i for i, g in enumerate(tx.GROUPS)}
    m = bo.groupby(["ano", "mes", "grupo", "via_publica", "no_municipio"]).size()
    meta["arquivos"]["mensal.json"] = dump(
        "mensal.json",
        [
            [YEARS.index(a), int(mes) - 1, groups[g], int(v), int(c), int(n)]
            for (a, mes, g, v, c, n) in ((*k, n) for k, n in m.items())
        ],
    )
    h = bo[bo["hora"].notna()].groupby(["ano", "grupo", "via_publica", "dia_semana", "hora"]).size()
    meta["arquivos"]["hora_semana.json"] = dump(
        "hora_semana.json",
        [
            [YEARS.index(a), groups[g], int(v), int(d), int(hr), int(n)]
            for (a, g, v, d, hr), n in h.items()
        ],
    )
    meta["hora_disponivel"] = round(float(bo["hora"].notna().mean()), 3)

    # Strava: segmentos válidos, exposição por célula e traçados simplificados.
    seg, seg_audit = load_segments(STRAVA, boundary_utm)
    meta["strava"] = seg_audit
    # Traçados: simplificação de 15 m e polilinha codificada (formato Google, ~5 bytes/ponto).
    tracks = []
    for s in seg.sort_values("tentativas_ano").itertuples(index=False):
        g = transform(TO_WGS, s.geometry.simplify(15))
        parts = list(g.geoms) if g.geom_type.startswith("Multi") else [g]
        tracks.append(
            [
                s.nome,
                s.modalidade,
                round(s.tentativas_ano),
                round(s.comprimento_m / 1000, 2),
                [encode_polyline(p.coords) for p in parts],
            ]
        )
    meta["arquivos"]["segmentos.json"] = dump("segmentos.json", tracks)

    dist = json.loads((GRIDS / "distritos.geojson").read_text(encoding="utf-8"))["features"]
    dist_polys = [transform(TO_UTM, shape(d["geometry"])) for d in dist]
    dist_names = [d["properties"]["nome"].title() for d in dist]

    # Grades: geometria recortada, área, cubo de crimes e exposição Strava.
    for size in SIZES:
        grid = json.loads((GRIDS / f"grade_{size}m.geojson").read_text(encoding="utf-8"))
        ids = [f["properties"]["id"] for f in grid["features"]]
        index = {c: i for i, c in enumerate(ids)}
        mapped[f"c{size}"] = (
            np.floor(mapped["x"] / size).astype(int).astype(str)
            + "_"
            + np.floor(mapped["y"] / size).astype(int).astype(str)
        )
        lost = int((~mapped[f"c{size}"].isin(index)).sum())
        strava = exposure_table(grid_exposure(seg, ids, size))
        names = cell_district(grid["features"], dist_polys, dist_names)
        cells = [
            {
                "id": c,
                "area": f["properties"]["area_m2"],
                "s": strava.get(c, [0, 0, 0, 0]),
                "d": names[k],
            }
            for k, (c, f) in enumerate(zip(ids, grid["features"]))
        ]
        geomfc = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": round_geom(shape(f["geometry"])),
                    "properties": {"i": i},
                }
                for i, f in enumerate(grid["features"])
            ],
        }
        meta["arquivos"][f"grade_{size}.json"] = dump(f"grade_{size}.json", geomfc)
        meta["arquivos"][f"celulas_{size}.json"] = dump(
            f"celulas_{size}.json",
            {"celulas": cells, "cubo": cube(mapped, f"c{size}", index), "bos_fora_da_grade": lost},
        )

    # Distritos (GeoSampa): mesma estrutura, para leitura administrativa.
    codes = [d["properties"]["codigo"] for d in dist]
    dindex = {c: i for i, c in enumerate(codes)}
    dstrava = exposure_table(polygon_exposure(seg, codes, dist_polys))
    dcells = [
        {"id": c, "nome": n, "area": round(p.area), "s": dstrava.get(c, [0, 0, 0, 0])}
        for c, n, p in zip(codes, dist_names, dist_polys)
    ]
    meta["arquivos"]["distritos.json"] = dump(
        "distritos.json",
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": round_geom(shape(d["geometry"]).simplify(0.0001)),
                    "properties": {"i": i},
                }
                for i, d in enumerate(dist)
            ],
            "unidades": dcells,
            "cubo": cube(mapped, "distrito", dindex),
        },
    )

    # Proveniência: hashes das entradas para conferir que agregados e análises são do mesmo dado.
    meta["entradas_sha256"] = {
        path.relative_to(ROOT).as_posix(): sha256(path)
        for path in [
            BO,
            STRAVA,
            BOUNDARY,
            GRIDS / "grade_1000m.geojson",
            GRIDS / "grade_500m.geojson",
            GRIDS / "distritos.geojson",
        ]
    }
    dump("meta.json", meta)
    print(
        json.dumps({k: v for k, v in meta.items() if k != "grupos"}, ensure_ascii=False, indent=2)
    )


if __name__ == "__main__":
    import sys

    copy_app() if "--app-only" in sys.argv else main()  # --app-only: só HTML/CSS/JS
