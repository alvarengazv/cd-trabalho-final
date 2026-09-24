"""Contrato da etapa futura: clean/records."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def clean_occurrences(records: pd.DataFrame, taxonomy: dict) -> pd.DataFrame:
    """Validar datas/coordenadas, restringir município, deduplicar e classificar apenas com
    taxonomia validada. Ausência de cobertura não equivale a zero.
    """
    deferred("clean/records")
