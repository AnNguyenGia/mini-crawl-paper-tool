"""Extracted document schemas produced by STEP 2 (Hybrid Extractors)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class ExtractionStatus(StrEnum):
    """Outcome status of extracting a single source."""

    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    SKIPPED = "skipped"


class ExtractedDocument(BaseModel):
    """Unified Markdown representation emitted by every Web and Document extractor.

    All downstream synthesis components consume `ExtractedDocument` rather than
    raw HTML, PDF binaries, or parser-specific objects.
    """

    model_config = ConfigDict(extra="forbid")

    document_id: str = Field(
        default_factory=lambda: f"D-{uuid4().hex[:8]}",
        min_length=2,
        max_length=64,
        description="Unique identifier for the extracted document artifact.",
    )
    source_id: str = Field(
        ...,
        min_length=2,
        max_length=64,
        description="Foreign key linking back to the originating `Source.source_id`.",
    )
    title: str = Field(
        default="",
        max_length=512,
        description="Extracted document title.",
    )
    markdown: str = Field(
        ...,
        description="Normalized Markdown content preserving headings, tables, math, and code.",
    )
    content_hash: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Deterministic hash (e.g. SHA-256) of normalized Markdown for deduplication.",
    )
    parser_name: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="Identifier and version of the extractor/parser that produced this document.",
    )
    status: ExtractionStatus = Field(
        default=ExtractionStatus.SUCCESS,
        description="Extraction fidelity status (success, partial, failed, skipped).",
    )
    page_count: int | None = Field(
        default=None,
        ge=0,
        description="Page or slide count when applicable (PDF, PPTX, DOCX).",
    )
    extraction_time_ms: float = Field(
        default=0.0,
        ge=0.0,
        description="Elapsed extraction time in milliseconds.",
    )
    token_count: int = Field(
        default=0,
        ge=0,
        description="Estimated token count of `markdown` for budget planning.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal extraction warnings (e.g. degraded math or table layout).",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional extraction metadata (section anchors, language, source URL/path).",
    )
