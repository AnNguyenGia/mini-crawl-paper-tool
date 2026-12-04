"""Extractor router and bounded concurrent extraction coordinator (STEP 2)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from ukmcp.extractors.base import BaseExtractor
from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.response import StageError
from ukmcp.schemas.source import Source, SourceType


@dataclass(slots=True)
class BatchExtractionResult:
    """Outcome container supporting partial success across multiple sources."""

    documents: list[ExtractedDocument] = field(default_factory=list)
    errors: list[StageError] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class ExtractorRouter:
    """Routes sources to matching extractors and executes bounded concurrent extraction."""

    def __init__(
        self,
        extractors: Mapping[SourceType, BaseExtractor],
        *,
        max_web_concurrency: int = 5,
        max_document_concurrency: int = 2,
    ) -> None:
        self._extractors = dict(extractors)
        self._max_web_concurrency = max_web_concurrency
        self._max_document_concurrency = max_document_concurrency

    def resolve(self, source: Source) -> BaseExtractor:
        """Select the primary `BaseExtractor` responsible for `source`.

        Args:
            source: Classified `Source` model.

        Returns:
            Matching `BaseExtractor` instance.

        Raises:
            UnsupportedSourceError: If no extractor is registered for `source.source_type`.
        """
        # TODO[EXTRACT-001]: Implement source-type-to-extractor resolution logic.
        #
        # Learning objectives:
        # - Apply the Strategy / Router pattern with Protocol-based extractors.
        # - Handle unknown or unsupported source types cleanly without crashing the pipeline.
        #
        # Implementation steps:
        # 1. Look up `source.source_type` in `self._extractors`.
        # 2. If `source.source_type == SourceType.UNKNOWN`, optionally infer from URL/path
        #    or raise `UnsupportedSourceError` with a clear diagnostic message.
        # 3. Return the resolved `BaseExtractor`.
        #
        # Acceptance criteria:
        # - Routes WEB_HTML to web extractor and document types to document extractors.
        # - Raises `UnsupportedSourceError` for unmapped types.
        raise NotImplementedError("TODO-EXTRACT-001")

    async def extract_many(self, sources: list[Source]) -> list[ExtractedDocument]:
        """Extract multiple sources concurrently with isolated failure handling.

        Args:
            sources: Ordered list of candidate sources to extract.

        Returns:
            List of successfully extracted `ExtractedDocument` objects.
        """
        # TODO[EXTRACT-002]: Implement bounded parallel extraction with partial success.
        #
        # Learning objectives:
        # - Understand `asyncio.Semaphore` and `asyncio.gather(..., return_exceptions=True)`.
        # - Separate I/O-bound web concurrency from CPU-heavy document parsing concurrency.
        # - Offload blocking parser calls with `asyncio.to_thread` to keep the loop responsive.
        #
        # Implementation steps:
        # 1. Create separate semaphores for web (`self._max_web_concurrency`) and document
        #    (`self._max_document_concurrency`) tasks.
        # 2. For each source, resolve extractor via `self.resolve(source)`.
        # 3. Execute extraction inside the appropriate semaphore and timeout boundary.
        # 4. Catch per-source exceptions so one broken URL or corrupt PDF does NOT abort
        #    the rest of the batch (partial success).
        # 5. Record structured `StageError` details for failed sources (consider returning or
        #    exposing `BatchExtractionResult` via `extract_batch` helper).
        # 6. Return all valid `ExtractedDocument` items in deterministic order.
        #
        # Acceptance criteria:
        # - Respects separate web and document concurrency limits.
        # - One failing source never crashes extraction of remaining sources.
        # - Event loop remains non-blocking during CPU-heavy parsing.
        raise NotImplementedError("TODO-EXTRACT-002")
