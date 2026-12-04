"""Mutable execution context carried through a single pipeline run."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter

from ukmcp.schemas.request import CollectKnowledgeRequest
from ukmcp.schemas.response import PipelineMetrics, StageError


@dataclass(slots=True)
class PipelineRunContext:
    """Per-request runtime state for tracing, metrics, warnings, and stage errors."""

    request: CollectKnowledgeRequest
    trace_id: str
    started_at: float = field(default_factory=perf_counter)
    metrics: PipelineMetrics = field(default_factory=PipelineMetrics)
    errors: list[StageError] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def elapsed_ms(self) -> float:
        """Return total wall-clock elapsed time since request start in milliseconds."""
        return (perf_counter() - self.started_at) * 1000.0
