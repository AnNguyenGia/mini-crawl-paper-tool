"""Resource exhaustion and decompression-bomb guardrails."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ResourceLimits:
    """Configurable upper bounds protecting CPU, memory, disk, and latency."""

    max_file_size_mb: int = 50
    max_pdf_pages: int = 200
    max_decompressed_size_mb: int = 150
    max_sources: int = 10
    request_timeout_seconds: int = 120

    @property
    def max_file_size_bytes(self) -> int:
        """Maximum permitted raw file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def max_decompressed_size_bytes(self) -> int:
        """Maximum permitted total uncompressed archive size in bytes."""
        return self.max_decompressed_size_mb * 1024 * 1024

    def check_file_size(self, size_bytes: int) -> None:
        """Verify that a file or download size does not exceed `max_file_size_bytes`.

        Raises:
            ResourceLimitError: If `size_bytes` is negative or exceeds the configured cap.
        """
        # TODO[SECURITY-006]: Implement file size, PDF page count, and archive bomb checks.
        #
        # Learning objectives:
        # - Defend against Denial-of-Service via giant files, 5000-page PDFs, and ZIP bombs
        #   inside DOCX/PPTX/XLSX/EPUB containers.
        #
        # Implementation steps:
        # 1. Raise `ResourceLimitError` if `size_bytes < 0` or exceeds `max_file_size_bytes`.
        # 2. Implement `check_pdf_pages` and `check_archive_decompression` using `zipfile.ZipFile`
        #    header inspection (`info.file_size`) WITHOUT extracting archive contents.
        #
        # Acceptance criteria:
        # - Rejects files above `max_file_size_mb`, PDFs above `max_pdf_pages`, and ZIP archives
        #   whose uncompressed sum exceeds `max_decompressed_size_mb`.
        _ = size_bytes
        raise NotImplementedError("TODO-SECURITY-006")

    def check_pdf_pages(self, page_count: int) -> None:
        """Verify that a PDF page count does not exceed `max_pdf_pages`."""
        # TODO[SECURITY-006]: Enforce `max_pdf_pages` bound.
        _ = page_count
        raise NotImplementedError("TODO-SECURITY-006")

    def check_archive_decompression(self, archive_path: Path) -> None:
        """Inspect ZIP-based document headers (DOCX/PPTX/XLSX/EPUB) to block zip bombs."""
        # TODO[SECURITY-006]: Sum uncompressed member sizes via `zipfile.ZipFile.infolist()`.
        _ = archive_path
        raise NotImplementedError("TODO-SECURITY-006")
