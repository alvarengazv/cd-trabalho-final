"""Extrai XLSX locais SSP para JSON da capital e relatórios sem microdados."""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ingest.ssp import export_ssp_workbook  # noqa: E402


def _export_one(job: tuple[Path, Path, Path, Path]) -> dict:
    source, output_dir, report_dir, raw_dir = job
    report = export_ssp_workbook(
        source,
        output_dir,
        report_dir,
        raw_dir,
        lambda message: print(message, flush=True),
    )
    return {
        "arquivo": source.name,
        "contagens": report["contagens"],
        "saida": report["saida"]["arquivo"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="*", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/processed/ssp")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "data/processed/ssp")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data/raw/ssp")
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Processos independentes por arquivo anual (padrão: 4)",
    )
    args = parser.parse_args()
    inputs = args.inputs or sorted(args.raw_dir.glob("SPDadosCriminais_*.xlsx"))
    if not inputs:
        parser.error("Nenhuma planilha SPDadosCriminais_*.xlsx encontrada")
    if args.workers < 1:
        parser.error("--workers precisa ser pelo menos 1")
    years = []
    import re

    for source in inputs:
        match = re.search(r"(20\d{2})", source.stem)
        if match is None:
            parser.error(f"Ano ausente no nome do arquivo {source.name}")
        years.append(match.group(1))
    if len(set(years)) != len(years):
        parser.error("Entradas devem possuir anos distintos para evitar conflito de saída")
    jobs = [(source, args.output_dir, args.report_dir, args.raw_dir) for source in inputs]
    if args.workers == 1 or len(jobs) == 1:
        results = [_export_one(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(jobs))) as executor:
            results = list(executor.map(_export_one, jobs))
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
