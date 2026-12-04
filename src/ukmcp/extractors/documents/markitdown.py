"""Office, notebook, and EPUB document extractor skeleton using MarkItDown (Branch 2B)."""

from __future__ import annotations

from ukmcp.extractors.downloader import DocumentDownloader
from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.source import Source
from ukmcp.security.limits import ResourceLimits
from ukmcp.security.path_validator import PathValidator


class MarkItDownExtractor:
    """Converts DOCX, PPTX, XLSX, EPUB, and IPYNB documents to normalized Markdown."""

    parser_name: str = "markitdown:v1"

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
        """Convert an Office, EPUB, or Jupyter Notebook document into Markdown.

        Args:
            source: Validated document `Source`.

        Returns:
            Normalized `ExtractedDocument` with section/slide/sheet markers.

        Raises:
            ResourceLimitError: If archive decompression or file size limits are exceeded.
            ExtractionError: If conversion fails.
        """
        # TODO[DOC-005]: Implement MarkItDown extraction for DOCX, PPTX, XLSX, EPUB, and IPYNB.
        #
        # Learning objectives:
        # - Guard against ZIP/OOXML decompression bombs before invoking office parsers.
        # - Preserve slide numbers (PPTX), sheet names (XLSX), and code/markdown cells (IPYNB).
        #
        # Implementation steps:
        # 1. Lazy-import `MarkItDown` from `markitdown`.
        # 2. Validate path/download source and check uncompressed ZIP member size sum against
        #    `self._limits` before parsing OOXML/EPUB containers.
        # 3. Run MarkItDown conversion inside `asyncio.to_thread` (never executing notebook cells
        #    or Office macros).
        # 4. Strip standalone image markdown tags and normalize table/heading output.
        # 5. Compute content hash, token estimate, and return `ExtractedDocument`.
        #
        # Acceptance criteria:
        # - Safely handles DOCX, PPTX, XLSX, EPUB, and IPYNB without executing code or macros.
        # - Blocks zip-bomb payloads before extraction.
        raise NotImplementedError("TODO-DOC-005")
