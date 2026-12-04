"""Firecrawl web extractor skeleton (alternative web crawling provider, Branch 2A)."""

from __future__ import annotations

import httpx

from ukmcp.schemas.document import ExtractedDocument
from ukmcp.schemas.source import Source
from ukmcp.security.url_validator import URLValidator


class FirecrawlExtractor:
    """Extracts Markdown from web pages via the Firecrawl API as an optional fallback."""

    parser_name: str = "firecrawl:v1"

    def __init__(
        self,
        api_key: str | None,
        url_validator: URLValidator,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._api_key = api_key
        self._url_validator = url_validator
        self._http_client = http_client
        self._timeout_seconds = timeout_seconds

    async def extract(self, source: Source) -> ExtractedDocument:
        """Fetch Markdown for a web source via Firecrawl.

        Args:
            source: Web `Source` with a valid HTTP/HTTPS `url`.

        Returns:
            Normalized `ExtractedDocument`.

        Raises:
            ExtractionError: If credentials are missing or the Firecrawl API fails.
        """
        # TODO[WEB-003]: Implement optional Firecrawl web extractor adapter.
        #
        # Learning objectives:
        # - Swap web crawling providers transparently via the `BaseExtractor` Protocol.
        #
        # Implementation steps:
        # 1. Validate `source.url` with `self._url_validator`.
        # 2. Verify `self._api_key` is configured.
        # 3. Check official Firecrawl API docs for `/v1/scrape` Markdown-only options.
        # 4. Call API asynchronously, strip image tags, compute content hash and metrics.
        # 5. Return validated `ExtractedDocument`.
        #
        # Acceptance criteria:
        # - Implements `BaseExtractor` identically to `Crawl4AIExtractor`.
        # - Never exposes API credentials in logs or exceptions.
        raise NotImplementedError("TODO-WEB-003")
