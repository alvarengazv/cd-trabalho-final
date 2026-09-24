"""Contrato da etapa futura: viz/figures."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from src.contracts import deferred


def build_figures(panel: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Produzir mapas agregados, séries, dispersões, heatmaps e clusters; informar
    denominadores, cobertura, fontes, raio e incerteza. Nunca publicar pontos
    individuais por padrão.
    """
    deferred("viz/figures")
