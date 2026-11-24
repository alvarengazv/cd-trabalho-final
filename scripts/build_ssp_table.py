"""Executar da raiz: python -m scripts.build_ssp_table

Achata as extrações ``data/processed/ssp/ssp_capital_{ano}.json`` (2022–2026) em
``data/interim/ssp/ssp_linhas_2022_2026.parquet``. Requer o extra ``analysis``.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from src.ingest.ssp_table import build_table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/interim/ssp/ssp_linhas_2022_2026.parquet"


def main():
    sources = {y: ROOT / f"data/processed/ssp/ssp_capital_{y}.json" for y in range(2022, 2027)}
    missing = [str(p) for p in sources.values() if not p.exists()]
    if missing:
        raise SystemExit("Extrações ausentes: " + ", ".join(missing))
    info = build_table(sources, OUT)
    info.update(
        saida=str(OUT.relative_to(ROOT)),
        gerado_em_utc=datetime.now(timezone.utc).isoformat(),
        unidade="linha original da planilha, sem deduplicação",
    )
    OUT.with_suffix(".manifest.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
