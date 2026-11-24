"""Executar da raiz: python -m scripts.build_bo_table

Entrada: ``data/interim/ssp/ssp_linhas_2022_2026.parquet`` (scripts.build_ssp_table).
Saída: ``data/interim/ssp/ssp_bo_2022_2026.parquet`` + auditoria JSON com cada perda.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union

from src.analysis import taxonomy as tx
from src.analysis.bo import locate, to_bo

ROOT = Path(__file__).resolve().parents[1]
ROWS = ROOT / "data/interim/ssp/ssp_linhas_2022_2026.parquet"
OUT = ROOT / "data/interim/ssp/ssp_bo_2022_2026.parquet"
BOUNDARY = ROOT / "data/interim/geography/sao_paulo_capital_ibge_2022_wgs84.geojson"
DISTRICTS = ROOT / "data/processed/grades_crimes/distritos.geojson"


def main():
    rows = pd.read_parquet(ROWS)
    unknown = sorted({tx.norm(n) for n in rows["natureza"].dropna()} - set(tx.NATURE_GROUP))
    if unknown:
        raise SystemExit(f"Naturezas sem grupo definido: {unknown}")
    geo = json.loads(BOUNDARY.read_text(encoding="utf-8"))
    boundary = unary_union([shape(f["geometry"]) for f in geo.get("features", [geo])])
    districts = json.loads(DISTRICTS.read_text(encoding="utf-8"))["features"]
    bo = locate(to_bo(rows), boundary, districts)
    bo.to_parquet(OUT, index=False)
    audit = {
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "entradas_sha256": {
            path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (ROWS, BOUNDARY, DISTRICTS)
        },
        "linhas": int(len(rows)),
        "linhas_sem_chave": int(rows["chave"].isna().sum()),
        "bos": int(len(bo)),
        "bos_varias_linhas": int((bo["linhas"] > 1).sum()),
        "bos_varias_naturezas": int(bo["naturezas"].str.contains("|", regex=False).sum()),
        "bos_conflito_data_ou_coordenada": int(bo["conflito"].sum()),
        "bos_por_status_coordenada": bo["status_coord"].value_counts().to_dict(),
        "bos_endereco_vedado": int(bo["logradouro_vedado"].sum()),
        "bos_no_municipio": int(bo["no_municipio"].sum()),
        "bos_sem_distrito_no_municipio": int((bo["no_municipio"] & bo["distrito"].isna()).sum()),
        "bos_por_grupo": bo["grupo"].value_counts(dropna=False).to_dict(),
        "bos_por_ano_fato": bo["ano"].value_counts(dropna=False).sort_index().to_dict(),
        "cobertura_coordenada_por_ano_fato": (
            bo.groupby("ano")["no_municipio"].mean().round(4).to_dict()
        ),
        "cobertura_coordenada_por_grupo": (
            bo.groupby("grupo")["no_municipio"].mean().round(4).to_dict()
        ),
        "faixa_horaria": bo["faixa"].value_counts().to_dict(),
        "hora_disponivel": float(bo["hora"].notna().mean()),
    }
    audit = {
        k: ({str(a): b for a, b in v.items()} if isinstance(v, dict) else v)
        for k, v in audit.items()
    }
    OUT.with_suffix(".audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    print(json.dumps(audit, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
