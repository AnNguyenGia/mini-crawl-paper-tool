"""Search provider abstractions and concrete adapter skeletons."""

from __future__ import annotations

from ukmcp.scout.providers.base import BaseSearchProvider
from ukmcp.scout.providers.exa import ExaSearchProvider
from ukmcp.scout.providers.searxng import SearXNGSearchProvider
from ukmcp.scout.providers.tavily import TavilySearchProvider

__all__ = [
    "BaseSearchProvider",
    "ExaSearchProvider",
    "SearXNGSearchProvider",
    "TavilySearchProvider",
]
