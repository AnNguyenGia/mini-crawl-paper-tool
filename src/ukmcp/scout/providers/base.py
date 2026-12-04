"""Search provider protocol for STEP 1 (Source Scout)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ukmcp.schemas.source import Source


@runtime_checkable
class BaseSearchProvider(Protocol):
    """Provider-agnostic interface for internet search backends (Tavily, Exa, SearXNG)."""

    @property
    def provider_name(self) -> str:
        """Unique identifier for this search provider."""
        ...

    async def search(self, query: str, limit: int) -> list[Source]:
        """Retrieve candidate sources matching `query`.

        Args:
            query: Normalized user search query.
            limit: Maximum number of candidate sources to return.

        Returns:
            Normalized list of `Source` models.

        Raises:
            SearchProviderError: If the upstream provider request fails.
        """
        ...
