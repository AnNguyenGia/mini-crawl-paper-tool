"""Unit test skeletons for STEP 2 (Extractor Routing) and content hashing."""

from __future__ import annotations

import pytest

from tests.fixtures.sample_documents import make_web_source
from ukmcp.dependencies import AppContainer
from ukmcp.utils.hashing import compute_content_hash


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-EXTRACT-001")
def test_extractor_router_resolves_web_extractor(app_container: AppContainer) -> None:
    extractor = app_container.extractor_router.resolve(make_web_source())
    assert extractor.parser_name.startswith("crawl4ai")


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-FOUNDATION-001")
def test_content_hash_normalizes_crlf_and_lf() -> None:
    hash_lf = compute_content_hash("# Title\nLine 1\n")
    hash_crlf = compute_content_hash("# Title\r\nLine 1\r\n")
    assert hash_lf == hash_crlf
    assert len(hash_lf) == 64
