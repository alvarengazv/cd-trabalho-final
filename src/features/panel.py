"""Contrato da etapa futura: features/panel."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def build_station_month(
    mobility: pd.DataFrame, crimes: pd.DataFrame, station_context: pd.DataFrame
) -> pd.DataFrame:
    """Produzir chave única station_id/year_month por cenário de raio, calendário completo e
    flags de cobertura; lags por estação com meses ausentes preservados.
    """
    deferred("features/panel")
