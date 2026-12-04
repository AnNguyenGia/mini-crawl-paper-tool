"""Fast-path PDF extractor skeleton using PyMuPDF4LLM (Branch 2B)."""

from __future__ import annotations

from pathlib import Path

from ukmcp.extractors.downloader import DocumentDownloader
from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.source import Source
from ukmcp.security.limits import ResourceLimits
from ukmcp.security.path_validator import PathValidator


class PyMuPDFExtractor:
    """Fast-path extractor for clean, text-native PDF documents using PyMuPDF4LLM.

    Intended for lightweight PDFs that do not require deep OCR or complex
    scientific layout reconstruction. Complex PDFs should route or fall back
    to `DoclingExtractor`.
    """

    parser_name: str = "pymupdf4llm:v1"

    def __init__(
        self,
        path_validator: PathValidator,
        downloader: DocumentDownloader,
        limits: ResourceLimits,
    ) -> None:
        self._path_validator = path_validator
        self._downloader = downloader
        self._limits = limits

    async def extract(self, source: Source) -> ExtractedDocument:
        """Extract Markdown from a simple PDF source with page markers.

        Args:
            source: PDF `Source` pointing to a local file or remote URL.

        Returns:
            Normalized `ExtractedDocument` with page count and citation metadata.

        Raises:
            ResourceLimitError: If PDF exceeds `max_file_size_mb` or `max_pdf_pages`.
            ExtractionError: If extraction fails or text density indicates scanned PDF.
        """
        # TODO[DOC-003]: Implement fast-path PDF extraction with PyMuPDF4LLM.
        #
        # Learning objectives:
        # - Offload synchronous CPU-bound PDF parsing via `asyncio.to_thread`.
        # - Detect scanned / low-text-density PDFs to trigger fallback to `DoclingExtractor`.
        # - Enforce `max_pdf_pages` and `max_file_size_bytes` before full conversion.
        #
        # Implementation steps:
        # 1. Resolve local file (via `self._path_validator`) or download remote URL
        #    (via `self._downloader` into a temporary directory that is always cleaned up).
        # 2. Verify file signature (`%PDF-`) and check page count against `max_pdf_pages`.
        # 3. Check official `pymupdf4llm` API (`to_markdown(..., page_chunks=True)`) and run it
        #    inside `asyncio.to_thread`.
        # 4. Preserve per-page anchors (`<!-- page: N -->` or structured metadata) for citations.
        # 5. Inspect output quality; add explicit warnings or trigger fallback if equations/tables
        #    appear degraded or pages contain negligible text.
        # 6. Return `ExtractedDocument` with SHA-256 content hash and extraction latency.
        #
        # Acceptance criteria:
        # - Never blocks the asyncio event loop.
        # - Rejects oversized or excessive-page PDFs before processing all pages.
        # - Always cleans up temporary downloaded files.
        raise NotImplementedError("TODO-DOC-003")

    def is_fast_path_eligible(self, pdf_path: Path) -> bool:
        """Heuristically determine whether a PDF can be parsed cleanly on the fast path.

        Args:
            pdf_path: Local path to a validated PDF file.

        Returns:
            True if the PDF has native selectable text and simple layout; False otherwise.
        """
        # TODO[DOC-003]: Implement fast-path eligibility heuristic (text layer vs scanned/complex).
        _ = pdf_path
        raise NotImplementedError("TODO-DOC-003")
