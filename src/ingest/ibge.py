"""Contrato da etapa futura: ingest/ibge."""

from __future__ import annotations

from pathlib import Path

from src.contracts import deferred


def ingest_ibge(source_urls: list[str], raw_dir: Path) -> list[Path]:
    """Preservar malha e atributos Censo 2022; filtrar geocódigo municipal 3550308 somente na
    camada intermediária.
    """
    deferred("ingest/ibge")
