"""Synthesized knowledge, citation, and protected block schemas (STEP 3)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Citation(BaseModel):
    """Source attribution entry tying synthesized claims to verifiable origins."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    citation_id: str = Field(
        ...,
        min_length=1,
        max_length=32,
        description="Short reference label used inside XML context (e.g. 'S1').",
    )
    source_id: str = Field(
        ...,
        min_length=2,
        max_length=64,
        description="Matching `Source.source_id` from upstream extraction.",
    )
    title: str = Field(
        default="",
        max_length=512,
        description="Title of the cited source.",
    )
    url: str | None = Field(
        default=None,
        description="Source URL if the citation points to a web/remote resource.",
    )
    local_path: str | None = Field(
        default=None,
        description="Local path if the citation points to an authorized local file.",
    )
    page_number: int | None = Field(
        default=None,
        ge=1,
        description="1-based page number for paginated documents (e.g. PDF).",
    )
    section: str | None = Field(
        default=None,
        max_length=256,
        description="Heading or section anchor inside the source document.",
    )
    line_range: str | None = Field(
        default=None,
        max_length=64,
        description="Line span for source code or plain text citations (e.g. 'L10-L45').",
    )


class KnowledgeSection(BaseModel):
    """A logical topic section inside the synthesized `KnowledgeContext`."""

    model_config = ConfigDict(extra="forbid")

    section_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Unique XML-safe section identifier (e.g. 'section_1').",
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=256,
        description="Concise heading summarizing this knowledge section.",
    )
    content: str = Field(
        ...,
        description="Synthesized Markdown body with restored protected blocks.",
    )
    citation_refs: list[str] = Field(
        default_factory=list,
        description="List of `Citation.citation_id` references supporting this section.",
    )


class ProtectedBlock(BaseModel):
    """Verbatim high-precision block preserved untouched across LLM synthesis."""

    model_config = ConfigDict(extra="forbid")

    block_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Deterministic placeholder token ID (e.g. 'CODE_001', 'MATH_001').",
    )
    block_type: Literal["code", "math", "table"] = Field(
        ...,
        description="Category of protected content.",
    )
    source_id: str = Field(
        ...,
        min_length=2,
        max_length=64,
        description="Originating source identifier for provenance tracking.",
    )
    content: str = Field(
        ...,
        description="Exact verbatim Markdown/LaTeX/code block content.",
    )
    language: str | None = Field(
        default=None,
        max_length=64,
        description="Optional programming language tag for fenced code blocks.",
    )


class KnowledgeContext(BaseModel):
    """Structured Long Context produced by STEP 3 (Synthesizer & Packager)."""

    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        ...,
        min_length=1,
        description="Original user query that drove knowledge synthesis.",
    )
    summary: str = Field(
        default="",
        description="High-level executive synthesis answering the query.",
    )
    sections: list[KnowledgeSection] = Field(
        default_factory=list,
        description="Ordered topical knowledge sections with source attributions.",
    )
    citations: list[Citation] = Field(
        default_factory=list,
        description="Verified source bibliography referenced by `sections`.",
    )
    preserved_code_blocks: list[ProtectedBlock] = Field(
        default_factory=list,
        description="Source code blocks protected from LLM alteration.",
    )
    preserved_math_blocks: list[ProtectedBlock] = Field(
        default_factory=list,
        description="LaTeX/mathematical expressions protected from LLM alteration.",
    )
    preserved_tables: list[ProtectedBlock] = Field(
        default_factory=list,
        description="Structured Markdown tables protected from LLM alteration.",
    )
    total_tokens: int = Field(
        default=0,
        ge=0,
        description="Total estimated token count of the synthesized context.",
    )
    truncated: bool = Field(
        default=False,
        description="True when source material exceeded `max_context_tokens` and was trimmed.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Synthesis, conflict, truncation, or fidelity warnings.",
    )
    packaged_xml: str | None = Field(
        default=None,
        description="Final XML-escaped `<collected_knowledge>` representation for MCP clients.",
    )
