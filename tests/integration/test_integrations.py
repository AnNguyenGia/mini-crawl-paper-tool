"""Integration test skeletons (explicitly skipped until provider adapters are implemented).

Never make live paid API calls inside default CI runs. Use mocked transports or
opt-in local services (e.g. Redis via Docker Compose `--profile cache`).
"""

from __future__ import annotations

import pytest


@pytest.mark.integration
@pytest.mark.skip(reason="TODO-SCOUT-001: Implement Tavily/Exa/SearXNG provider integration first.")
async def test_search_provider_integration() -> None:
    raise NotImplementedError("TODO-SCOUT-001")


@pytest.mark.integration
@pytest.mark.skip(reason="TODO-WEB-001: Implement Crawl4AI web extraction first.")
async def test_crawl4ai_integration() -> None:
    raise NotImplementedError("TODO-WEB-001")


@pytest.mark.integration
@pytest.mark.skip(reason="TODO-DOC-003..005: Implement PyMuPDF/Docling/MarkItDown parsers first.")
async def test_document_parser_integration() -> None:
    raise NotImplementedError("TODO-DOC-004")


@pytest.mark.integration
@pytest.mark.skip(reason="TODO-LLM-001: Implement LiteLLM gateway with mocked transport first.")
async def test_llm_gateway_integration() -> None:
    raise NotImplementedError("TODO-LLM-001")


@pytest.mark.integration
@pytest.mark.skip(reason="TODO-CACHE-003: Implement RedisCache and test against local Redis.")
async def test_redis_cache_integration() -> None:
    raise NotImplementedError("TODO-CACHE-003")


@pytest.mark.integration
@pytest.mark.skip(
    reason="TODO-MCP-001..003: Verify stdio and streamable-http MCP client roundtrip."
)
async def test_mcp_transport_integration() -> None:
    raise NotImplementedError("TODO-MCP-001")
