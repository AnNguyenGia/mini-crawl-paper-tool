"""Unit tests for deterministic text normalization and SHA-256 hashing."""

from __future__ import annotations

import hashlib

import pytest

from ukmcp.utils.hashing import compute_content_hash, normalize_for_hashing


@pytest.mark.unit
def test_normalize_line_endings_crlf_cr_lf() -> None:
    lf_text = "# Heading\nParagraph 1\nParagraph 2\n"
    crlf_text = "# Heading\r\nParagraph 1\r\nParagraph 2\r\n"
    cr_text = "# Heading\rParagraph 1\rParagraph 2\r"
    mixed_text = "# Heading\r\nParagraph 1\rParagraph 2\n"

    expected = "# Heading\nParagraph 1\nParagraph 2"
    assert normalize_for_hashing(lf_text) == expected
    assert normalize_for_hashing(crlf_text) == expected
    assert normalize_for_hashing(cr_text) == expected
    assert normalize_for_hashing(mixed_text) == expected

    hashes = {
        compute_content_hash(lf_text),
        compute_content_hash(crlf_text),
        compute_content_hash(cr_text),
        compute_content_hash(mixed_text),
    }
    assert len(hashes) == 1


@pytest.mark.unit
def test_normalize_strips_boundary_blank_lines_only() -> None:
    raw = "\n  \t \r\n    def indented() -> int:\n        return 1\n\t \n\n"
    assert normalize_for_hashing(raw) == "    def indented() -> int:\n        return 1"


@pytest.mark.unit
def test_normalize_empty_and_whitespace_only() -> None:
    empty_sha256 = hashlib.sha256(b"").hexdigest()
    for payload in ("", "\n", "\r\n\r\n", "   \t  \n  "):
        assert normalize_for_hashing(payload) == ""
        assert compute_content_hash(payload) == empty_sha256


@pytest.mark.unit
def test_preserves_fenced_code_block_whitespace() -> None:
    code_a = "```python\n    def f():\n\n        return 'a'\n```"
    code_b = "```python\n    def f():\n        return 'a'\n```"
    code_c = "```python\n  def f():\n\n        return 'a'\n```"

    assert normalize_for_hashing(f"\n\n{code_a}\n\n") == code_a
    assert compute_content_hash(code_a) != compute_content_hash(code_b)
    assert compute_content_hash(code_a) != compute_content_hash(code_c)


@pytest.mark.unit
def test_unicode_and_semantic_sensitivity() -> None:
    text_a = "Tiếng Việt — Hà Nội 2026 — 日本語\n"
    text_b = "Tiếng Việt — Hà Nội 2025 — 日本語\n"

    digest_a = compute_content_hash(text_a)
    digest_b = compute_content_hash(text_b)

    assert len(digest_a) == 64
    assert digest_a == digest_a.lower()
    assert digest_a != digest_b
