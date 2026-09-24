"""Contrato da etapa futura: ingest/geosampa."""

from __future__ import annotations

from pathlib import Path

from src.contracts import deferred


def ingest_geosampa(service_url: str, layer: str, raw_dir: Path) -> Path:
    """Descobrir camadas via GetCapabilities e obter geometria via GetFeature ou download
    oficial. WMS é representação, não substitui geometria analítica.
    """
    deferred("ingest/geosampa")
