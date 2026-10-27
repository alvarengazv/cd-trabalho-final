"""Executar da raiz: python -m scripts.collect_strava_segments --help."""

import argparse
from pathlib import Path

from src.ingest.strava_batch import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=Path("data/scraped/segmentos_sao_paulo_busca_ampliada.csv"))
    parser.add_argument("--checkpoint", type=Path,
                        default=Path("data/raw/strava/busca_ampliada.sqlite3"))
    parser.add_argument("--output", type=Path,
                        default=Path("data/processed/strava/segmentos_busca_ampliada_api.csv"))
    parser.add_argument("--max-requests", type=int)
    parser.add_argument("--export-only", action="store_true")
    args = parser.parse_args()
    if args.max_requests is not None and args.max_requests < 0:
        parser.error("--max-requests deve ser >= 0")
    try:
        run(args.input, args.checkpoint, args.output, args.max_requests, args.export_only)
    except (ValueError, RuntimeError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
