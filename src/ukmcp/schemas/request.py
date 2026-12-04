"""Request schemas for Universal Knowledge MCP."""

from __future__ import annotations

from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CollectKnowledgeRequest(BaseModel):
    """Normalized input contract for the `collect_knowledge` pipeline.

    Attributes:
        request_id: Unique correlation identifier for tracing and metrics.
        query: Natural-language knowledge or research question.
        local_file_paths: Optional local file paths (must pass PathValidator).
        urls: Optional explicit URLs to inspect directly (must pass URLValidator).
        max_sources: Maximum number of sources to extract and synthesize.
        max_context_tokens: Upper token budget for the packaged Long Context.
        enable_web_search: Whether STEP 1 (Source Scout) should query web search.
        enable_web_crawl: Whether web URLs should be fetched and converted to Markdown.
        enable_document_parsing: Whether PDF/Office/code/text documents may be parsed.
        language: Preferred language code (e.g. ``en``, ``vi``) for synthesis output.
        timeout_seconds: End-to-end request deadline in seconds.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    request_id: str = Field(
        default_factory=lambda: uuid4().hex,
        min_length=8,
        max_length=64,
        description="Unique correlation ID for this knowledge collection request.",
    )
    query: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User knowledge query or topic to investigate.",
    )
    local_file_paths: list[str] = Field(
        default_factory=list,
        max_length=50,
        description="Optional local document or source code paths inside allowed roots.",
    )
    urls: list[str] = Field(
        default_factory=list,
        max_length=50,
        description="Optional explicit HTTP/HTTPS URLs to extract directly.",
    )
    max_sources: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of sources selected for extraction.",
    )
    max_context_tokens: int = Field(
        default=30_000,
        ge=1_000,
        le=500_000,
        description="Maximum token budget for the final synthesized Long Context.",
    )
    enable_web_search: bool = Field(
        default=True,
        description="Enable Source Scout web discovery when True.",
    )
    enable_web_crawl: bool = Field(
        default=True,
        description="Enable web crawling for HTML URLs when True.",
    )
    enable_document_parsing: bool = Field(
        default=True,
        description="Enable parsing for PDF, Office, notebook, and source code files.",
    )
    language: str = Field(
        default="auto",
        min_length=2,
        max_length=16,
        description="Preferred output language code ('auto', 'en', 'vi', etc.).",
    )
    timeout_seconds: int = Field(
        default=120,
        ge=5,
        le=600,
        description="Overall execution timeout for the request in seconds.",
    )

    @field_validator("query")
    @classmethod
    def _ensure_non_blank_query(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("query must not be blank.")
        return value

    @field_validator("local_file_paths", "urls")
    @classmethod
    def _strip_empty_entries(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if item.strip()]
