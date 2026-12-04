"""Exa search provider skeleton (alternative neural search backend)."""

from __future__ import annotations

import httpx

from ukmcp.schemas.source import Source


class ExaSearchProvider:
    """Search adapter for the Exa Search API."""

    provider_name: str = "exa"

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
        """Retrieve relevant sources from the Exa API.

        Args:
            query: Normalized search query string.
            limit: Maximum number of results to fetch.

        Returns:
            Normalized list of `Source` objects.

        Raises:
            SearchProviderError: If credentials are missing or the API call fails.
        """
        # TODO[SCOUT-002]: Implement Exa search provider integration.
        #
        # Learning objectives:
        # - Practice Dependency Inversion by implementing the same BaseSearchProvider contract.
        # - Compare semantic/neural search response fields against keyword search providers.
        #
        # Implementation steps:
        # 1. Verify `self._api_key` is configured.
        # 2. Check official Exa API docs for auth headers and `/search` request schema.
        # 3. Execute async HTTP request using HTTPX with configured timeout.
        # 4. Normalize published dates, scores, URLs, and titles into `Source` models.
        # 5. Map network/API failures to `SearchProviderError`.
        #
        # Acceptance criteria:
        # - Interchangeable with TavilySearchProvider via configuration only.
        # - Returns at most `limit` validated `Source` models.
        # - Passes unit tests using mocked HTTP responses.
        raise NotImplementedError("TODO-SCOUT-002")
