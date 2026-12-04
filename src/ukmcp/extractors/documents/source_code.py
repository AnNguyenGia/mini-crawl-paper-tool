"""Native source code, CSV, and structured data (JSON/YAML/TOML) extractor skeleton."""

from __future__ import annotations

from ukmcp.extractors.downloader import DocumentDownloader
from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.source import Source
from ukmcp.security.limits import ResourceLimits
from ukmcp.security.path_validator import PathValidator


class SourceCodeExtractor:
    """Reads source code and structured text files without ever executing them.

    Preserves exact code formatting inside fenced Markdown code blocks and
    records line ranges (`L1-LN`) to support accurate source code citations.
    """

    parser_name: str = "native-code:v1"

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
        """Read source code, CSV, or JSON/YAML/TOML and format as Markdown.

        Args:
            source: Local or remote `Source` classified as SOURCE_CODE, CSV, or STRUCTURED_DATA.

        Returns:
            `ExtractedDocument` containing fenced code blocks or Markdown tables with line metadata.

        Raises:
            PathSecurityError: If a local file lies outside `allowed_local_roots`.
            ResourceLimitError: If file size exceeds configured limits.
            ExtractionError: If decoding fails or file is binary.
        """
        # TODO[DOC-006]: Implement safe source code, CSV, and structured text extraction.
        #
        # Learning objectives:
        # - Safely decode arbitrary UTF-8/text files without executing any file contents.
        # - Format CSV files into Markdown tables using Python's stdlib `csv` module.
        # - Record line-range anchors so citations can reference exact lines (`L10-L42`).
        #
        # Implementation steps:
        # 1. Validate local path (or download remote text file) and verify file size.
        # 2. Detect binary null bytes and reject non-text files cleanly.
        # 3. Map file extension to Markdown language tag (`.py` -> `python`, `.ts` -> `ts`, etc.).
        # 4. For CSV, render header + rows as a Markdown table (with row cap warning if huge).
        # 5. For code & JSON/YAML/TOML, wrap content inside fenced code blocks (choosing a fence
        #    longer than any backtick sequence inside the file to avoid fence breakage).
        # 6. Populate `metadata` with line count and language, compute content hash, and return.
        #
        # Acceptance criteria:
        # - Preserves code verbatim (zero altered tokens or dropped indentation).
        # - Never executes code, imports Python modules, or evaluates YAML unsafe tags.
        raise NotImplementedError("TODO-DOC-006")
