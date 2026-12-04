"""SearXNG self-hosted search provider skeleton."""

from __future__ import annotations

import httpx

from ukmcp.schemas.source import Source


class SearXNGSearchProvider:
    """Search adapter for a self-hosted SearXNG metasearch instance."""

    provider_name: str = "searxng"

    def __init__(
        self,
        base_url: str | None,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/") if base_url else None
        self._http_client = http_client
        self._timeout_seconds = timeout_seconds

    async def search(self, query: str, limit: int) -> list[Source]:
        """Retrieve relevant sources from a configured SearXNG endpoint.

        Args:
            query: Normalized search query string.
            limit: Maximum number of results to fetch.

        Returns:
            Normalized list of `Source` objects.

        Raises:
            SearchProviderError: If base URL is missing or the request fails.
        """
        # TODO[SCOUT-003]: Implement SearXNG search provider integration.
        #
        # Learning objectives:
        # - Integrate an open-source metasearch engine with JSON output.
        # - Filter out image/video categories so only text and document links enter the pipeline.
        #
        # Implementation steps:
        # 1. Verify `self._base_url` is configured and uses an allowed HTTP/HTTPS scheme.
        # 2. Query `{base_url}/search` with `q`, `format=json`, and text-oriented categories.
        # 3. Apply timeout and error handling via `httpx.AsyncClient`.
        # 4. Normalize result items into `Source` schemas, truncating to `limit`.
        #
        # Acceptance criteria:
        # - Works with zero paid API keys against a local/private SearXNG instance.
        # - Filters out standalone image search results.
        # - Raises `SearchProviderError` when SearXNG returns non-200 or invalid JSON.
        raise NotImplementedError("TODO-SCOUT-003")
