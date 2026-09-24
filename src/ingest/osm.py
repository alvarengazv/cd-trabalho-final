"""Contrato da etapa futura: ingest/osm."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shapely.geometry import Polygon

from src.contracts import deferred


def ingest_osm(polygon: Polygon, raw_dir: Path) -> Path:
    """Usar OSMnx com cache e snapshot datado; a fotografia atual do OSM não será apresentada
    como observação histórica mensal 2022–2025.
    """
    deferred("ingest/osm")
