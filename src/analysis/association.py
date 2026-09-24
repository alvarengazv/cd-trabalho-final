"""Contrato da etapa futura: analysis/association."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def fit_count_association(panel: pd.DataFrame) -> object:
    """Estimar Poisson/NB com controles, efeitos de estação e calendário, mobilidade² e
    defasagens bidirecionais. Avaliar sobredispersão e não inferir causalidade.
    """
    deferred("analysis/association")
