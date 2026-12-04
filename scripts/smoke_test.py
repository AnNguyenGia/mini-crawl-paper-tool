"""Offline smoke test verifying package imports, configuration, DI, and MCP tool registration.

Runs cleanly without Redis, paid APIs, or cloud credentials.
"""

from __future__ import annotations

import asyncio
import sys

from ukmcp import __version__
from ukmcp.config import AppSettings
from ukmcp.dependencies import build_container
from ukmcp.schemas import CollectKnowledgeRequest, ResponseStatus
from ukmcp.server import create_mcp_server


async def _run_smoke_checks() -> None:
    settings = AppSettings(app_env="test", mcp_transport="stdio", cache_enabled=False)
    container = build_container(settings)
    try:
        # 1. Verify schema validation works.
        req = CollectKnowledgeRequest(query="Smoke test query for UK-MCP")
        assert req.query == "Smoke test query for UK-MCP"

        # 2. Verify FastMCP server instantiates and advertises expected tool schemas.
        server = create_mcp_server(settings)
        tools = await server.list_tools()
        tool_names = sorted(tool.name for tool in tools)
        expected = ["collect_knowledge", "extract_local_file", "extract_url", "search_sources"]
        assert tool_names == expected, f"Expected tools {expected}, got {tool_names}"

        # 3. Verify unimplemented tool explicitly reports NOT_IMPLEMENTED (no fake data).
        tool_result = await server.call_tool(
            "collect_knowledge",
            {"query": "What is Model Context Protocol?"},
        )
        assert ResponseStatus.NOT_IMPLEMENTED.value in str(tool_result)

        print(f"[smoke_test] UK-MCP v{__version__} OK | registered tools: {tool_names}")
    finally:
        await container.aclose()


def main() -> None:
    try:
        asyncio.run(_run_smoke_checks())
    except Exception as exc:
        print(f"[smoke_test] FAILED: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
