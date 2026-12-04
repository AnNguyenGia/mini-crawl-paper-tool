"""Reusable test fixture builders for schemas, documents, and adversarial samples."""

from __future__ import annotations

from ukmcp.schemas import (
    Citation,
    ExtractedDocument,
    ExtractionStatus,
    KnowledgeContext,
    KnowledgeSection,
    ProtectedBlock,
    Source,
    SourceType,
)


def make_web_source(
    url: str = "https://example.org/docs/mcp",
    *,
    source_id: str = "S-web-01",
    title: str = "MCP Architecture Overview",
) -> Source:
    """Build a valid sample web `Source`."""
    return Source(
        source_id=source_id,
        title=title,
        url=url,
        source_type=SourceType.WEB_HTML,
        mime_type="text/html",
    )


def make_extracted_document(
    *,
    source_id: str = "S-web-01",
    markdown: str = (
        "# Heading\n\nBody text.\n\n"
        "```python\ndef add(a: int, b: int) -> int:\n    return a + b\n```\n"
    ),
) -> ExtractedDocument:
    """Build a valid sample `ExtractedDocument`."""
    return ExtractedDocument(
        document_id="D-doc-01",
        source_id=source_id,
        title="Sample Document",
        markdown=markdown,
        content_hash="a" * 64,
        parser_name="test-parser:v1",
        status=ExtractionStatus.SUCCESS,
        token_count=42,
    )


def make_knowledge_context() -> KnowledgeContext:
    """Build a valid sample `KnowledgeContext` with protected code, math, and citations."""
    return KnowledgeContext(
        query="How does attention scaling work?",
        summary="Scaled dot-product attention divides by sqrt(d_k).",
        sections=[
            KnowledgeSection(
                section_id="section_1",
                title="Attention Formula",
                content=(
                    "The formula is "
                    "$$\\text{Attention}(Q,K,V)=\\text{softmax}(QK^T/\\sqrt{d_k})V$$."
                ),
                citation_refs=["S1"],
            )
        ],
        citations=[
            Citation(
                citation_id="S1",
                source_id="S-web-01",
                title="Attention Is All You Need",
                url="https://example.org/paper.pdf",
                page_number=4,
            )
        ],
        preserved_math_blocks=[
            ProtectedBlock(
                block_id="MATH_001",
                block_type="math",
                source_id="S-web-01",
                content="$$\\text{Attention}(Q,K,V)=\\text{softmax}(QK^T/\\sqrt{d_k})V$$",
            )
        ],
        total_tokens=128,
        truncated=False,
    )
