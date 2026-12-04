"""Unit tests verifying completed Pydantic v2 schemas, validation rules, and enums."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from ukmcp.schemas import (
    Citation,
    CollectKnowledgeRequest,
    CollectKnowledgeResponse,
    ExtractedDocument,
    ExtractionStatus,
    KnowledgeContext,
    PipelineMetrics,
    PipelineStage,
    ResponseStatus,
    Source,
    SourceType,
    StageError,
)


@pytest.mark.unit
def test_collect_knowledge_request_defaults_are_isolated() -> None:
    req_a = CollectKnowledgeRequest(query="Explain FastMCP")
    req_b = CollectKnowledgeRequest(query="Explain Pydantic v2")

    req_a.urls.append("https://example.org")
    assert req_b.urls == []
    assert req_a.request_id != req_b.request_id
    assert req_a.max_sources == 10
    assert req_a.max_context_tokens == 30_000


@pytest.mark.unit
def test_collect_knowledge_request_rejects_blank_query_and_extra_fields() -> None:
    with pytest.raises(ValidationError):
        CollectKnowledgeRequest(query="   ")

    with pytest.raises(ValidationError):
        CollectKnowledgeRequest.model_validate({"query": "valid", "unknown_flag": True})


@pytest.mark.unit
def test_source_requires_url_or_local_path() -> None:
    with pytest.raises(ValidationError, match=r"url.*local_path"):
        Source(title="Missing location")

    valid_web = Source(url="https://example.org/doc.pdf", source_type=SourceType.PDF)
    assert valid_web.source_type == SourceType.PDF

    valid_local = Source(local_path="./data/input/doc.md", source_type=SourceType.MARKDOWN)
    assert valid_local.local_path == "./data/input/doc.md"


@pytest.mark.unit
def test_source_score_bounds_validation() -> None:
    with pytest.raises(ValidationError):
        Source(url="https://example.org", relevance_score=1.5)

    with pytest.raises(ValidationError):
        Source(url="https://example.org", credibility_score=-0.1)


@pytest.mark.unit
def test_extracted_document_and_response_serialization_round_trip() -> None:
    doc = ExtractedDocument(
        source_id="S-001",
        title="Doc Title",
        markdown="# Title\nContent",
        content_hash="0" * 64,
        parser_name="docling:v1",
        status=ExtractionStatus.SUCCESS,
        page_count=5,
        extraction_time_ms=125.5,
        token_count=300,
    )
    assert doc.status == ExtractionStatus.SUCCESS

    ctx = KnowledgeContext(
        query="test",
        summary="summary",
        citations=[Citation(citation_id="S1", source_id="S-001", title="Doc Title")],
    )
    response = CollectKnowledgeResponse(
        request_id="req-12345678",
        status=ResponseStatus.PARTIAL_SUCCESS,
        context=ctx,
        metrics=PipelineMetrics(successful_sources=1, failed_sources=1),
        errors=[
            StageError(
                stage=PipelineStage.HYBRID_EXTRACTOR,
                source_id="S-002",
                error_type="ExtractionError",
                message="Timed out",
                retryable=True,
            )
        ],
    )

    payload = response.model_dump_json()
    restored = CollectKnowledgeResponse.model_validate_json(payload)
    assert restored.status == ResponseStatus.PARTIAL_SUCCESS
    assert restored.metrics.successful_sources == 1
    assert restored.errors[0].stage == PipelineStage.HYBRID_EXTRACTOR
