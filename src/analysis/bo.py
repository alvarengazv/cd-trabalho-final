"""Passagem de linhas SSP para BOs candidatos, com grupo de crime, tempo e localização.

Unidade de saída: chave candidata (delegacia + NUM_BO + ANO_BO). Regras:
- grupo principal pela hierarquia de ``taxonomy`` (um BO conta uma única vez);
- data, hora e coordenada da primeira linha; chaves cujas linhas divergem em data ou
  coordenada são marcadas ``conflito`` e ficam fora das análises espaciais;
- via pública somente quando todas as linhas da chave têm subtipo "Via Pública";
- coordenada utilizável = plausível no envelope da capital e coberta pelo limite IBGE 2022.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely import STRtree, points
from shapely.geometry import shape

from src.analysis import taxonomy as tx

TO_UTM = Transformer.from_crs(4326, 31983, always_xy=True)


def to_bo(rows: pd.DataFrame) -> pd.DataFrame:
    """Agrega linhas (tabela de ``ssp_table``) em BOs candidatos."""
    rows = rows[rows["chave"].notna()].copy()
    rows["grupo"] = rows["natureza"].map(tx.nature_group)
    rows["via"] = rows["subtipo_local"].map(tx.is_public_road)
    rows["natureza_n"] = rows["natureza"].map(tx.norm)
    grouped = rows.groupby("chave", sort=False)
    first = grouped.first()
    signature = rows[["chave", "data_fato", "lat", "lon"]].astype(str).drop_duplicates()
    conflict = signature.groupby("chave").size() > 1
    out = pd.DataFrame(index=first.index)
    out["ano_arquivo"] = first["ano_arquivo"]
    out["data_fato"] = first["data_fato"]
    out["hora_txt"] = first["hora"]
    out["periodo_txt"] = first["periodo"]
    out["lat"], out["lon"] = first["lat"], first["lon"]
    out["status_coord"] = first["status_coord"]
    out["logradouro_vedado"] = grouped["logradouro_vedado"].any()
    out["linhas"] = grouped.size()
    out["naturezas"] = grouped["natureza_n"].agg(lambda s: "|".join(sorted(set(s))))
    out["grupo"] = grouped["grupo"].agg(lambda s: tx.main_group(set(s)))
    out["via_publica"] = grouped["via"].all()
    out["conflito"] = conflict.reindex(out.index, fill_value=False)
    out["hora"] = out["hora_txt"].map(tx.hour_of).astype("Int8")
    out["faixa"] = [tx.period_of(h, p) for h, p in zip(out["hora_txt"], out["periodo_txt"])]
    date = pd.to_datetime(out["data_fato"], errors="coerce")
    out["ano"] = date.dt.year.astype("Int16")
    out["mes"] = date.dt.month.astype("Int8")
    out["dia_semana"] = date.dt.dayofweek.astype("Int8")  # 0 = segunda
    return out.drop(columns=["hora_txt", "periodo_txt"]).reset_index()


def locate(bo: pd.DataFrame, boundary, districts: list[dict]) -> pd.DataFrame:
    """Projeta para EPSG:31983, testa o limite municipal e atribui distrito (GeoSampa)."""
    ok = (bo["status_coord"] == "plausivel_envelope_capital") & ~bo["conflito"]
    x, y = TO_UTM.transform(bo["lon"].to_numpy(float), bo["lat"].to_numpy(float))
    bo["x"], bo["y"] = np.where(ok, x, np.nan), np.where(ok, y, np.nan)
    pts = points(bo.loc[ok, "lon"].to_numpy(float), bo.loc[ok, "lat"].to_numpy(float))
    inside = np.zeros(len(bo), dtype=bool)
    inside[np.flatnonzero(ok.to_numpy())] = _covers(boundary, pts)
    bo["no_municipio"] = inside
    polys = [shape(d["geometry"]) for d in districts]
    tree = STRtree(polys)
    idx_pt, idx_poly = tree.query(pts, predicate="within")
    code = np.full(len(pts), None, dtype=object)
    code[idx_pt] = [districts[i]["properties"]["codigo"] for i in idx_poly]
    bo["distrito"] = None
    bo.loc[ok, "distrito"] = code
    bo.loc[~bo["no_municipio"], ["x", "y", "distrito"]] = [np.nan, np.nan, None]
    return bo


def _covers(boundary, pts):
    import shapely

    shapely.prepare(boundary)
    return shapely.covers(boundary, pts)
