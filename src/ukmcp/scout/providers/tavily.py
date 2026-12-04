"""Tavily search provider skeleton (primary search backend)."""

from __future__ import annotations

import httpx

from ukmcp.schemas.source import Source


class TavilySearchProvider:
    """Search adapter for the Tavily Search API.

    Credentials are injected from configuration (`AppSettings.tavily_api_key`)
    and must never be hardcoded or logged.
    """

    provider_name: str = "tavily"

    def __init__(
        self,
        api_key: str | None,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._api_key = api_key
        self._http_client = http_client
        self._timeout_seconds = timeout_seconds

    async def search(self, query: str, limit: int) -> list[Source]:
        """Retrieve relevant sources from the Tavily API.

        Args:
            query: Normalized search query string.
            limit: Maximum number of results to fetch.

        Returns:
            Normalized list of `Source` objects.

        Raises:
            SearchProviderError: If credentials are missing or the API call fails.
        """
        # TODO[SCOUT-001]: Implement Tavily search provider integration.
        #
        # Learning objectives:
        # - Understand asynchronous HTTP requests with HTTPX.
        # - Understand API authentication and safe error propagation.
        # - Understand normalizing external JSON payloads into Pydantic schemas.
        #
        # Implementation steps:
        # 1. Verify `self._api_key` is present; raise ConfigurationError/SearchProviderError if not.
        # 2. Validate `query` (non-empty) and `limit` (positive integer).
        # 3. Check official Tavily Search API documentation for endpoint and payload fields
        #    (explicitly disable image search results to stay within project scope).
        # 4. Send async POST request with timeout, retry, and rate-limit handling.
        # 5. Handle HTTP 4xx/5xx, timeouts, and malformed JSON responses cleanly.
        # 6. Map each search result into a `Source` instance with title, url, metadata, and score.
        # 7. Return at most `limit` validated `Source` objects.
        #
        # Acceptance criteria:
        # - Returns at most `limit` sources and never includes standalone image results.
        # - Handles invalid or error API responses by raising `SearchProviderError`.
        # - Never leaks `self._api_key` in exceptions or logs.
        # - Passes mocked unit tests without making live network calls.
        raise NotImplementedError("TODO-SCOUT-001")
