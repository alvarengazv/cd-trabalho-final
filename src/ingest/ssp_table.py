"""Consolida as extrações JSON da SSP (uma linha por linha original) em tabela colunar.

Não deduplica nem classifica: apenas achata os campos já extraídos por ``src.ingest.ssp``
para permitir auditorias e agregações reprodutíveis. A unidade continua sendo a linha
original da planilha; a passagem para BO candidato é feita em ``src.analysis.bo``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

COLUMNS = {
    "ano_arquivo": pa.int16(),
    "id_linha": pa.string(),
    "chave": pa.string(),
    "data_fato": pa.string(),
    "data_registro": pa.string(),
    "hora": pa.string(),
    "periodo": pa.string(),
    "lat": pa.float64(),
    "lon": pa.float64(),
    "status_coord": pa.string(),
    "rubrica": pa.string(),
    "natureza": pa.string(),
    "conduta": pa.string(),
    "tipo_local": pa.string(),
    "subtipo_local": pa.string(),
    "bairro": pa.string(),
    "logradouro_vedado": pa.bool_(),
}


def _row(year: int, r: dict) -> dict:
    loc = r["localidade"]
    logradouro = loc.get("logradouro") or ""
    return {
        "ano_arquivo": year,
        "id_linha": r["id_linha"],
        "chave": r.get("chave_bo_candidata_sha256"),
        "data_fato": r.get("data_ocorrencia"),
        "data_registro": r.get("data_registro"),
        "hora": None if r.get("hora_ocorrencia") is None else str(r["hora_ocorrencia"]),
        "periodo": r.get("periodo_ocorrencia"),
        "lat": loc.get("latitude"),
        "lon": loc.get("longitude"),
        "status_coord": r["qualidade"]["coordenadas"],
        "rubrica": r["tipo_crime"].get("rubrica"),
        "natureza": r["tipo_crime"].get("natureza_apurada"),
        "conduta": r.get("descr_conduta"),
        "tipo_local": r["local"].get("tipo"),
        "subtipo_local": r["local"].get("subtipo"),
        "bairro": None if loc.get("bairro") is None else str(loc["bairro"]),
        # A SSP substitui o endereço por um aviso de vedação em crimes sensíveis.
        "logradouro_vedado": str(logradouro).upper().startswith("VEDA"),
    }


def iter_records(path: Path):
    """Lê o JSON gravado em fluxo (um registro por linha) sem carregar o arquivo inteiro."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for raw in stream:
            digest.update(raw)
            text = raw.decode("utf-8").strip().rstrip(",")
            if text.startswith('{"id_linha"'):
                yield json.loads(text)
    iter_records.last_sha256 = digest.hexdigest()


def build_table(sources: dict[int, Path], output: Path, batch: int = 200_000) -> dict:
    """Grava um Parquet com todas as linhas; confere o SHA-256 de cada fonte no manifesto."""
    schema = pa.schema(list(COLUMNS.items()))
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_suffix(".parquet.partial")
    counts, hashes = {}, {}
    with pq.ParquetWriter(partial, schema, compression="zstd") as writer:
        for year, path in sorted(sources.items()):
            manifest = json.loads(path.with_suffix(".manifest.json").read_text(encoding="utf-8"))
            rows, n = [], 0
            for record in iter_records(path):
                rows.append(_row(year, record))
                n += 1
                if len(rows) >= batch:
                    writer.write_table(pa.Table.from_pylist(rows, schema=schema))
                    rows = []
            if rows:
                writer.write_table(pa.Table.from_pylist(rows, schema=schema))
            if iter_records.last_sha256 != manifest["saida"]["sha256"]:
                raise ValueError(f"{path.name}: SHA-256 difere do manifesto da extração")
            counts[year], hashes[year] = n, iter_records.last_sha256
    partial.replace(output)
    return {"linhas_por_arquivo": counts, "sha256_fontes": hashes}
