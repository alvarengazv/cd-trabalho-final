"""Contrato da etapa futura: models/forecast."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def fit_forecast(panel: pd.DataFrame) -> object:
    """Prever crime(t+1); separar pelo ano do alvo: treino2022–23, validação2024, teste2025.
    Dez2023→jan2024 pertence à validação. Ajustar transformações só no treino.
    """
    deferred("models/forecast")
