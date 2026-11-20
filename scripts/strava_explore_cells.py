"""Executar da raiz: python -m scripts.strava_explore_cells --help."""
import argparse
import json
import os
import subprocess
import sqlite3
from datetime import datetime
from contextlib import closing
from pathlib import Path

from scripts import strava_automatic as oauth
from src.ingest.strava_explore import exclusive_lock, run
from src.ingest.strava_batch import utcnow

ROOT = Path(__file__).resolve().parents[1]


def load_credentials():
    if os.name == 'nt':
        return json.loads(oauth.crypt(oauth.VAULT.read_bytes(),True))
    result = subprocess.run(['pass','show','strava/oauth'],capture_output=True,text=True,check=True)
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid',type=Path,default=ROOT/'data/processed/grades_crimes/grade_500m.geojson')
    parser.add_argument('--known',type=Path,default=ROOT/'data/scraped/segmentos_sao_paulo_busca_ampliada.csv')
    parser.add_argument('--checkpoint',type=Path,default=ROOT/'data/raw/strava/explore_500m.sqlite3')
    parser.add_argument('--output-dir',type=Path,default=ROOT/'data/processed/strava/explore_500m')
    parser.add_argument('--max-requests',type=int)
    parser.add_argument('--plan-only',action='store_true',help='Prepara/checkpoint e exporta sem cofre nem API')
    parser.add_argument('--export-only',action='store_true',help='Reconstrói CSV/status sem cofre nem API')
    args = parser.parse_args()
    if args.max_requests is not None and args.max_requests < 0:
        parser.error('--max-requests precisa ser >= 0')
    oauth.VAULT = ROOT/'data/local/strava_credentials.dpapi'
    try:
        # Mesmo lock do coletor de detalhes: evita duas rotações simultâneas do refresh token.
        with exclusive_lock(oauth.VAULT.with_suffix('.lock')):
            offline = args.plan_only or args.export_only
            old_checkpoint = ROOT/'data/raw/strava/busca_ampliada.sqlite3'
            if not offline and old_checkpoint.exists():
                with closing(sqlite3.connect(old_checkpoint.as_uri()+'?mode=ro',uri=True)) as db:
                    pauses = [datetime.fromisoformat(r[0]) for r in db.execute(
                        'SELECT resume_after FROM responses WHERE resume_after IS NOT NULL')]
                if pauses and utcnow() < max(pauses):
                    print(f'Cota compartilhada do coletor de detalhes: aguardar até {max(pauses).isoformat()} (UTC).')
                    offline = True
            run(args.grid,args.known,args.checkpoint,args.output_dir,load_credentials,oauth.refresh,
                args.max_requests,offline)
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError) as exc:
        # Não exibir stdout/stderr do cofre ou valores de credenciais.
        if isinstance(exc,subprocess.CalledProcessError):
            parser.exit(1,'Falha ao ler/salvar cofre pass; conferir GPG e configuração local.\n')
        parser.exit(1,f'{exc}\n')


if __name__ == '__main__':
    main()
