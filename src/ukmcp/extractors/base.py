"""Unified extractor protocol for STEP 2 (Hybrid Content & Document Extractor)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.source import Source


@runtime_checkable
class BaseExtractor(Protocol):
    """Common asynchronous interface implemented by all Web and Document extractors."""

    @property
    def parser_name(self) -> str:
        """Unique parser identifier and version string (used in metadata and cache keys)."""
        ...

    async def extract(self, source: Source) -> ExtractedDocument:
        """Extract normalized Markdown and metadata from a single `Source`.

        Args:
            source: Validated web URL or authorized local file `Source`.

        Returns:
            Normalized `ExtractedDocument` with content hash and extraction metrics.

        Raises:
            ExtractionError: If extraction fails or produces unusable output.
            SecurityViolationError: If the source violates URL, path, or size guardrails.
        """
        ...
