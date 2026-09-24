"""Contratos de pesquisa; nenhuma instância implica cobertura validada."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


class PipelineNotImplementedError(NotImplementedError):
    """A etapa analítica ou legada ainda não foi implementada."""


@dataclass(frozen=True)
class SourceArtifact:
    """Original imutável e proveniência; URL/termos precisam de verificação."""

    path: Path
    source_url: str
    downloaded_at_utc: str
    sha256: str
    license_or_terms: str


@dataclass(frozen=True)
class StudyScope:
    """Janela criminal e unidade do protocolo Strava × SSP.

    A janela de crimes não é a janela dos contadores all-time do Strava.
    Raios ficam indefinidos até justificativa para o suporte espacial linear.
    """

    first_month: str = "2022-01"
    last_month: str = "2025-12"
    metric_crs: str = "EPSG:31983"
    primary_radius_m: float | None = None
    sensitivity_radius_m: float | None = None
    unit: Literal["segment_snapshot"] = "segment_snapshot"
    strava_counter_period: Literal["all_time_at_snapshot"] = "all_time_at_snapshot"


def deferred(stage: str) -> None:
    """Bloqueia explicitamente a execução de uma etapa ainda não implementada."""
    raise PipelineNotImplementedError(
        f"{stage}: implementação futura. Esta etapa permanece desabilitada no fluxo de extração."
    )