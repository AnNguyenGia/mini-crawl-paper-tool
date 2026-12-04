"""Unit tests verifying FastMCP server tool registration and honest unimplemented responses."""

from __future__ import annotations

from pathlib import Path

import pytest

from ukmcp.config import AppSettings
from ukmcp.schemas import ResponseStatus
from ukmcp.server import create_mcp_server


@pytest.mark.unit
async def test_mcp_server_registers_expected_tool_schemas(test_settings: AppSettings) -> None:
    server = create_mcp_server(test_settings)
    tools = await server.list_tools()
    tool_names = sorted(tool.name for tool in tools)
    assert tool_names == [
        "collect_knowledge",
        "extract_local_file",
        "extract_url",
        "search_sources",
    ]


@pytest.mark.unit
async def test_collect_knowledge_reports_not_implemented_without_fake_data(
    test_settings: AppSettings,
) -> None:
    server = create_mcp_server(test_settings)
    result = await server.call_tool(
        "collect_knowledge",
        {"query": "What is Model Context Protocol?"},
    )
    rendered = str(result)
    assert ResponseStatus.NOT_IMPLEMENTED.value in rendered
    assert "TODO-PIPELINE-001" in rendered


@pytest.mark.unit
async def test_remote_http_mode_blocks_local_file_paths(allowed_root: Path) -> None:
    remote_settings = AppSettings(
        app_env="test",
        mcp_transport="streamable-http",
        allowed_local_roots=[str(allowed_root)],
    )
    server = create_mcp_server(remote_settings)
    result = await server.call_tool(
        "collect_knowledge",
        {
            "query": "Read local file",
            "local_file_paths": [str(allowed_root / "secret.pdf")],
            "enable_web_search": False,
        },
    )
    rendered = str(result)
    assert "PathSecurityError" in rendered
    assert ResponseStatus.FAILED.value in rendered
