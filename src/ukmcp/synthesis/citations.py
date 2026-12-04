"""Citation registry and provenance validation for STEP 3."""

from __future__ import annotations

from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.knowledge import Citation, KnowledgeContext


class CitationValidator:
    """Builds canonical citation registries and verifies every citation reference exists."""

    def build_registry(self, documents: list[ExtractedDocument]) -> list[Citation]:
        """Create deterministic short citation IDs (`S1`, `S2`, ...) from extracted documents.

        Args:
            documents: Extracted documents entering synthesis.

        Returns:
            Ordered list of `Citation` records linked to `ExtractedDocument.source_id`.
        """
        # TODO[SYNTHESIS-004]: Build citation registry and validate section citation references.
        #
        # Learning objectives:
        # - Prevent hallucinated citations by grounding every `citation_id` in real sources.
        # - Preserve page numbers, section headings, and source code line ranges.
        #
        # Implementation steps:
        # 1. Assign sequential IDs (`S1`, `S2`, ...) to unique source documents.
        # 2. Extract URL/local_path, title, page_number, section, and line_range from metadata.
        # 3. Return the canonical list of `Citation` schemas.
        #
        # Acceptance criteria:
        # - Every document maps to a unique `citation_id`.
        # - Preserves `url` or `local_path` without fabrication.
        raise NotImplementedError("TODO-SYNTHESIS-004")

    def validate(
        self,
        context: KnowledgeContext,
        documents: list[ExtractedDocument],
    ) -> list[str]:
        """Verify that every citation and `citation_ref` in `context` resolves to `documents`.

        Args:
            context: Synthesized `KnowledgeContext`.
            documents: Source `ExtractedDocument` list used during synthesis.

        Returns:
            List of validation error messages (empty list means all citations are valid).
        """
        # TODO[SYNTHESIS-004]: Validate citation grounding and detect dangling or invented refs.
        #
        # Implementation steps:
        # 1. Build set of valid `source_id` values from `documents`.
        # 2. Verify every `Citation.source_id` in `context.citations` exists in valid sources.
        # 3. Verify every `section.citation_refs` entry exists in `context.citations`.
        # 4. Flag sections that lack any citation reference as a warning or validation error.
        #
        # Acceptance criteria:
        # - Detects invented citation IDs (e.g. `S99`) and mismatched `source_id` values.
        # - Returns an empty list only when all citations are grounded.
        _ = (context, documents)
        raise NotImplementedError("TODO-SYNTHESIS-004")
