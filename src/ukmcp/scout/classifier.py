"""Source classification logic for STEP 1 (Source Scout).

Determines whether a URL or local path represents HTML, PDF, Office document,
notebook, plain text, structured data, or source code by combining MIME
Content-Type inspection with file extension heuristics.
"""

from __future__ import annotations

import httpx

from ukmcp.schemas.source import Source


class SourceClassifier:
    """Classifies candidate sources into canonical `SourceType` values."""

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._http_client = http_client

    async def classify(self, source: Source) -> Source:
        """Classify a source using extension heuristics and optional MIME detection.

        Args:
            source: Candidate `Source` with `url` or `local_path`.

        Returns:
            Updated `Source` copy with populated `source_type` and `mime_type`.
        """
        return await classify_source(source, http_client=self._http_client)


async def classify_source(
    source: Source,
    *,
    http_client: httpx.AsyncClient | None = None,
) -> Source:
    """Classify a `Source` into a concrete `SourceType`.

    Args:
        source: Candidate source to inspect.
        http_client: Optional shared HTTPX client for lightweight HEAD requests.

    Returns:
        New `Source` instance with resolved `source_type` and `mime_type`.

    Raises:
        SecurityViolationError: If a remote URL fails SSRF validation before HEAD probing.
    """
    # TODO[SCOUT-004]: Implement source type classification (Content-Type + extension).
    #
    # Learning objectives:
    # - Understand MIME types vs URL/file extensions (e.g. arXiv PDF URLs without `.pdf`).
    # - Handle lightweight HTTP HEAD inspection safely without downloading full payloads.
    # - Reject standalone image MIME types (`image/*`) per project scope.
    #
    # Implementation steps:
    # 1. Inspect `source.mime_type` first if already provided.
    # 2. For local paths, infer MIME/type from extension and optional magic bytes.
    # 3. For remote URLs, parse path extension (`urllib.parse.urlparse`), and when ambiguous
    #    issue a safe HEAD request (after SSRF validation) to inspect `Content-Type`.
    # 4. Map detected type to `SourceType` (WEB_HTML, PDF, DOCX, PPTX, XLSX, CSV, MARKDOWN,
    #    TEXT, IPYNB, EPUB, SOURCE_CODE, STRUCTURED_DATA, or UNKNOWN).
    # 5. Explicitly avoid classifying standalone images as valid extraction targets.
    # 6. Return `source.model_copy(update={"source_type": ..., "mime_type": ...})`.
    #
    # Acceptance criteria:
    # - Correctly classifies HTML, PDF, Office docs, Markdown, and source code files.
    # - Handles URLs with query strings and extensionless PDF endpoints.
    # - Never mutates the input `Source` in place.
    _ = http_client
    raise NotImplementedError("TODO-SCOUT-004")
