"""Executar da raiz: python -m scripts.validate_ssp_oficial [--baixar]

Confronta as contagens do projeto com a estatística OFICIAL da SSP-SP para o município de
São Paulo (página "Dados Mensais", https://www.ssp.sp.gov.br/estatistica/dados-mensais).

--baixar  consulta a API pública que alimenta a página (idMunicipio 565 = São Paulo) e grava
          os JSON de 2019–2026 em data/raw/ssp_oficial/ com SHA-256 em MANIFESTO.json.
Sem a opção, usa os JSON já arquivados.

A estatística oficial conta pelo MÊS DE REGISTRO; por isso o confronto é feito com BOs únicos
por natureza contados pela DATA_REGISTRO (e também pela data do fato, critério do projeto).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from src.analysis.taxonomy import norm

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/ssp_oficial"
ROWS = ROOT / "data/interim/ssp/ssp_linhas_2022_2026.parquet"
API = (
    "https://www.ssp.sp.gov.br/v1/OcorrenciasMensais/RecuperaDadosMensaisAgrupados"
    "?ano={ano}&grupoDelito=6&tipoGrupo=MUNIC%C3%8DPIO&idGrupo=565"
)
MESES = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]
# linha oficial -> naturezas do microdado (normalizadas)
INDICADORES = {
    "ROUBO - OUTROS": ["ROUBO - OUTROS"],
    "FURTO - OUTROS": ["FURTO - OUTROS"],
    "HOMICIDIO DOLOSO (2)": ["HOMICIDIO DOLOSO"],
    "LATROCINIO": ["LATROCINIO"],
    "TOTAL DE ESTUPRO (4)": ["ESTUPRO", "ESTUPRO DE VULNERAVEL"],
}


def baixar():
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {"fonte": "https://www.ssp.sp.gov.br/estatistica/dados-mensais",
                "endpoint": API, "municipio": "São Paulo (idMunicipio 565)",
                "acesso_utc": datetime.now(timezone.utc).isoformat(), "arquivos": {}}
    for ano in range(2019, 2027):
        r = requests.get(API.format(ano=ano), timeout=60)
        r.raise_for_status()
        path = RAW / f"dados_mensais_capital_{ano}.json"
        path.write_bytes(r.content)
        manifest["arquivos"][path.name] = {"sha256": hashlib.sha256(r.content).hexdigest(),
                                           "bytes": len(r.content)}
    (RAW / "MANIFESTO.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                        encoding="utf-8")


def oficial(ano: int, meses: int) -> dict[str, int]:
    """Soma dos primeiros ``meses`` meses de cada indicador oficial (após conferir o hash)."""
    path = RAW / f"dados_mensais_capital_{ano}.json"
    manifest = json.loads((RAW / "MANIFESTO.json").read_text(encoding="utf-8"))
    if hashlib.sha256(path.read_bytes()).hexdigest() != manifest["arquivos"][path.name]["sha256"]:
        raise ValueError(f"{path.name}: SHA-256 difere do manifesto")
    dados = json.loads(path.read_text(encoding="utf-8"))["data"][0]["listaDados"]
    out = {}
    for d in dados:
        nome = norm(d["delito"]["delito"])
        if nome in INDICADORES:
            out[nome] = sum(d[m] for m in MESES[:meses])
    return out


def projeto(rows: pd.DataFrame, ano: int, meses: int, campo: str) -> dict[str, int]:
    """BOs únicos por indicador com data (registro ou fato) nos primeiros ``meses`` meses."""
    mes = rows[campo].str[:7]
    janela = mes.between(f"{ano}-01", f"{ano}-{meses:02d}")
    out = {}
    for linha, naturezas in INDICADORES.items():
        sel = rows[janela & rows["natureza_n"].isin(naturezas)]
        out[linha] = int(sel["chave"].nunique())
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baixar", action="store_true")
    args = parser.parse_args()
    if args.baixar:
        baixar()
    rows = pd.read_parquet(ROWS, columns=["chave", "natureza", "data_registro", "data_fato"])
    rows["natureza_n"] = rows["natureza"].map(norm)
    print("| Indicador | Período | Oficial | Projeto por registro | Razão | Projeto por fato | Razão |")
    print("|---|---|---|---|---|---|---|")
    for ano, meses in [(2023, 12), (2024, 12), (2025, 12), (2025, 9), (2026, 9)]:
        of = oficial(ano, meses)
        reg = projeto(rows, ano, meses, "data_registro")
        fat = projeto(rows, ano, meses, "data_fato")
        for k in INDICADORES:
            periodo = f"{ano}" if meses == 12 else f"jan–set {ano}"
            print(f"| {k} | {periodo} | {of[k]:,} | {reg[k]:,} | {reg[k] / of[k]:.3f} | "
                  f"{fat[k]:,} | {fat[k] / of[k]:.3f} |")


if __name__ == "__main__":
    main()
