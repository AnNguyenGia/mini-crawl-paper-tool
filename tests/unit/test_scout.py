"""Unit test skeletons for STEP 1 (Source Scout) — marked xfail until Phase 2 is implemented."""

from __future__ import annotations

import pytest

from tests.fixtures.sample_documents import make_web_source
from ukmcp.dependencies import AppContainer
from ukmcp.schemas import Source, SourceType
from ukmcp.scout.classifier import classify_source
from ukmcp.scout.ranking import rank_sources


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SCOUT-007")
def test_url_normalization_and_deduplication(app_container: AppContainer) -> None:
    sources = [
        Source(url="https://Example.COM/docs/?utm_source=test#section"),
        Source(url="https://example.com/docs"),
    ]
    deduped = app_container.scout_service.deduplicate_sources(sources)
    assert len(deduped) == 1


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SCOUT-004")
async def test_source_classification_detects_pdf_and_html() -> None:
    pdf_source = Source(url="https://arxiv.org/pdf/1706.03762.pdf")
    classified = await classify_source(pdf_source)
    assert classified.source_type == SourceType.PDF


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SCOUT-005")
async def test_source_ranking_populates_scores() -> None:
    sources = [make_web_source()]
    ranked = await rank_sources(query="MCP architecture", sources=sources)
    assert len(ranked) == 1
    assert ranked[0].relevance_score is not None
