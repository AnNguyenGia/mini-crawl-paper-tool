"""Source discovery and classification schemas."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SourceType(StrEnum):
    """Canonical text and document source categories supported by UK-MCP.

    Note: Standalone image sources are intentionally excluded by project scope.
    """

    WEB_HTML = "web_html"
    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    XLSX = "xlsx"
    CSV = "csv"
    MARKDOWN = "markdown"
    TEXT = "text"
    IPYNB = "ipynb"
    EPUB = "epub"
    SOURCE_CODE = "source_code"
    STRUCTURED_DATA = "structured_data"
    UNKNOWN = "unknown"


class Source(BaseModel):
    """Normalized metadata record representing a candidate web or local source.

    Exactly one location reference (`url` or `local_path`) is typically set;
    at least one MUST be present so downstream extractors know how to fetch it.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_id: str = Field(
        default_factory=lambda: f"S-{uuid4().hex[:8]}",
        min_length=2,
        max_length=64,
        description="Stable identifier used to link extracted documents and citations.",
    )
    title: str = Field(
        default="",
        max_length=512,
        description="Human-readable title of the source if known.",
    )
    url: str | None = Field(
        default=None,
        description="Canonical HTTP/HTTPS URL for remote web or document sources.",
    )
    local_path: str | None = Field(
        default=None,
        description="Canonical local filesystem path for authorized local files.",
    )
    source_type: SourceType = Field(
        default=SourceType.UNKNOWN,
        description="Classified format used by ExtractorRouter to dispatch a parser.",
    )
    mime_type: str | None = Field(
        default=None,
        max_length=128,
        description="Detected or declared MIME media type (e.g. 'application/pdf').",
    )
    relevance_score: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Normalized query relevance score in [0.0, 1.0].",
    )
    credibility_score: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Normalized domain/source credibility score in [0.0, 1.0].",
    )
    published_at: datetime | None = Field(
        default=None,
        description="Publication or last-modified timestamp if available.",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Provider-specific metadata (author, snippet, domain, provider name).",
    )

    @model_validator(mode="after")
    def _validate_location_present(self) -> Source:
        if not self.url and not self.local_path:
            raise ValueError("Source must specify at least one of 'url' or 'local_path'.")
        return self
