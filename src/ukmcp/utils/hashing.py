"""Deterministic content normalization and cryptographic hashing utilities."""

from __future__ import annotations

import hashlib


def normalize_for_hashing(text: str) -> str:
    """Normalize line endings and ignorable blank lines prior to hashing.

    Converts CRLF (`\\r\\n`) and CR (`\\r`) line endings to LF (`\\n`), and removes
    leading and trailing blank lines (empty or horizontal-whitespace-only lines)
    without altering code indentation or whitespace inside fenced code blocks.

    Args:
        text: Raw Markdown or text payload.

    Returns:
        Canonical text representation suitable for deterministic SHA-256 hashing.
    """
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")

    start = 0
    end = len(lines)
    while start < end and lines[start].strip(" \t") == "":
        start += 1
    while end > start and lines[end - 1].strip(" \t") == "":
        end -= 1

    return "\n".join(lines[start:end])


def compute_content_hash(text: str) -> str:
    """Compute a deterministic SHA-256 hex digest over normalized text content.

    Args:
        text: Markdown or plain text to hash.

    Returns:
        64-character lowercase SHA-256 hex digest.
    """
    canonical = normalize_for_hashing(text)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
