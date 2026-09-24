"""Contrato da etapa futura: geo/assignment."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import geopandas as gpd

from src.contracts import deferred


def assign_nearest_station(
    crimes: gpd.GeoDataFrame, stations: gpd.GeoDataFrame, radius_m: int = 500
) -> gpd.GeoDataFrame:
    """Exigir EPSG:31983; atribuir cada ocorrência a um complexo mais próximo até 800m,
    desempatar por station_id e selecionar distâncias <= raio. Não duplicar integrações.
    """
    deferred("geo/assignment")
