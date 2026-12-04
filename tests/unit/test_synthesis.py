"""Unit test skeletons for STEP 3 (Synthesis: citations, token budget, protected blocks, XML)."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest

from tests.fixtures.sample_documents import make_extracted_document, make_knowledge_context
from ukmcp.synthesis.citations import CitationValidator
from ukmcp.synthesis.context_budget import ContextBudgetManager
from ukmcp.synthesis.integrity import IntegrityGuard, validate_integrity
from ukmcp.synthesis.packager import package_context


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SYNTHESIS-004")
def test_citation_validation_accepts_grounded_citations() -> None:
    validator = CitationValidator()
    errors = validator.validate(make_knowledge_context(), [make_extracted_document()])
    assert errors == []


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SYNTHESIS-003")
def test_token_budget_manager_truncates_gracefully() -> None:
    manager = ContextBudgetManager()
    large_doc = make_extracted_document(markdown="word " * 50_000)
    allocation = manager.fit_to_budget([large_doc], max_context_tokens=4000)
    assert allocation.total_tokens <= 4000
    assert allocation.truncated is True
    assert allocation.warnings


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SYNTHESIS-005")
def test_protected_block_extract_and_restore_round_trip() -> None:
    guard = IntegrityGuard()
    doc = make_extracted_document()
    bundle = guard.extract_protected_blocks(doc)
    restored = guard.restore_protected_blocks(bundle.sanitized_markdown, bundle.blocks)
    assert "def add(a: int, b: int) -> int:" in restored


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SYNTHESIS-006")
def test_validate_integrity_checks_protected_blocks() -> None:
    assert validate_integrity(make_knowledge_context(), [make_extracted_document()]) is True


@pytest.mark.unit
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO-SYNTHESIS-007")
def test_xml_packager_escapes_special_characters_and_parses_cleanly() -> None:
    ctx = make_knowledge_context()
    ctx.sections[0].content = "Code: `if a < b && c > d: print('<tag>')`"
    xml_text = package_context(ctx)
    root = ET.fromstring(xml_text)
    assert root.tag == "collected_knowledge"
