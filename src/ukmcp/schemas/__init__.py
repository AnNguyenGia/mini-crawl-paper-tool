"""Public data contracts (Pydantic v2 schemas and enums) for UK-MCP."""

from __future__ import annotations

from ukmcp.schemas.document import ExtractedDocument, ExtractionStatus
from ukmcp.schemas.knowledge import (
    Citation,
    KnowledgeContext,
    KnowledgeSection,
    ProtectedBlock,
)
from ukmcp.schemas.request import CollectKnowledgeRequest
from ukmcp.schemas.response import (
    CollectKnowledgeResponse,
    PipelineMetrics,
    PipelineStage,
    ResponseStatus,
    StageError,
)
from ukmcp.schemas.source import Source, SourceType

__all__ = [
    "Citation",
    "CollectKnowledgeRequest",
    "CollectKnowledgeResponse",
    "ExtractedDocument",
    "ExtractionStatus",
    "KnowledgeContext",
    "KnowledgeSection",
    "PipelineMetrics",
    "PipelineStage",
    "ProtectedBlock",
    "ResponseStatus",
    "Source",
    "SourceType",
    "StageError",
]
