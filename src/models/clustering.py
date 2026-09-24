"""Contrato da etapa futura: models/clustering."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def fit_station_clusters(station_features: pd.DataFrame) -> object:
    """Exploração com StandardScaler + KMeans; escolher k por silhouette e interpretação. Não
    usar clusters calculados com futuro como atributos preditivos.
    """
    deferred("models/clustering")
