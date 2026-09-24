"""Contrato da etapa futura: ingest/metro."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

from src.contracts import deferred


def ingest_metro(source_urls: list[str], raw_dir: Path) -> list[Path]:
    """Baixar recursos anuais oficiais e preservar originais; auditar unidade (total diário ou
    média), cobertura, estações e licença. Sem raspagem de HTML.
    """
    deferred("ingest/metro")
