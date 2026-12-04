"""Pipeline telemetry, stage error, and response schemas."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from ukmcp.schemas.knowledge import KnowledgeContext


class PipelineStage(StrEnum):
    """Named execution stages matching the observability trace tree."""

    VALIDATE_REQUEST = "validate_request"
    SOURCE_SCOUT = "source_scout"
    HYBRID_EXTRACTOR = "hybrid_extractor"
    SYNTHESIZER = "synthesizer"
    PACKAGE_CONTEXT = "package_context"


class ResponseStatus(StrEnum):
    """Top-level outcome status returned by MCP tools."""

    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILED = "failed"
    NOT_IMPLEMENTED = "not_implemented"


class StageError(BaseModel):
    """Structured diagnostic error scoped to a single pipeline stage and optional source."""

    model_config = ConfigDict(extra="forbid")

    stage: PipelineStage = Field(
        ...,
        description="Pipeline stage where the failure occurred.",
    )
    source_id: str | None = Field(
        default=None,
        description="Optional source identifier if the error is scoped to one source.",
    )
    error_type: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="Machine-readable error class or code.",
    )
    message: str = Field(
        ...,
        min_length=1,
        description="Safe human-readable error description (never includes credentials).",
    )
    retryable: bool = Field(
        default=False,
        description="Indicates whether retrying the operation might succeed.",
    )


class PipelineMetrics(BaseModel):
    """Execution latency, token accounting, cost, and source health metrics."""

    model_config = ConfigDict(extra="forbid")

    search_latency_ms: float = Field(default=0.0, ge=0.0)
    extraction_latency_ms: float = Field(default=0.0, ge=0.0)
    synthesis_latency_ms: float = Field(default=0.0, ge=0.0)
    total_latency_ms: float = Field(default=0.0, ge=0.0)
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    estimated_cost: float = Field(default=0.0, ge=0.0)
    successful_sources: int = Field(default=0, ge=0)
    failed_sources: int = Field(default=0, ge=0)
    cache_hits: int = Field(default=0, ge=0)


class CollectKnowledgeResponse(BaseModel):
    """Top-level response envelope returned by `collect_knowledge` MCP tool."""

    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Correlation ID copied from `CollectKnowledgeRequest.request_id`.",
    )
    status: ResponseStatus = Field(
        ...,
        description="Overall pipeline execution status.",
    )
    context: KnowledgeContext | None = Field(
        default=None,
        description="Synthesized Long Context when synthesis succeeded or partially succeeded.",
    )
    metrics: PipelineMetrics = Field(
        default_factory=PipelineMetrics,
        description="Execution latency, token usage, cost, and source counters.",
    )
    errors: list[StageError] = Field(
        default_factory=list,
        description="Structured errors collected across pipeline stages.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal warnings surfaced to the MCP client.",
    )
