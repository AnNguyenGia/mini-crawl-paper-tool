"""CLI entry point for Universal Knowledge MCP (`python -m ukmcp` or `ukmcp`)."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from ukmcp.config import AppSettings, TransportMode, get_settings
from ukmcp.server import create_mcp_server


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ukmcp",
        description="Universal Knowledge MCP (UK-MCP) server.",
    )
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default=None,
        help="Override MCP_TRANSPORT ('stdio' for Codex CLI, 'streamable-http' for remote).",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="Override bind host when running in streamable-http mode.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Override bind port when running in streamable-http mode.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    """Parse CLI overrides, initialize settings, and launch the FastMCP server."""
    args = _build_parser().parse_args(argv)
    base_settings = get_settings()

    updates: dict[str, object] = {}
    if args.transport is not None:
        updates["mcp_transport"] = args.transport
    if args.host is not None:
        updates["mcp_host"] = args.host
    if args.port is not None:
        updates["mcp_port"] = args.port

    settings: AppSettings = base_settings.model_copy(update=updates) if updates else base_settings
    server = create_mcp_server(settings)

    transport: TransportMode = settings.mcp_transport
    if transport == "streamable-http":
        # TODO[MCP-003]: Add bearer-token / OAuth authentication middleware before
        # exposing streamable-http on any non-loopback network interface.
        server.run(
            transport="streamable-http",
            host=settings.mcp_host,
            port=settings.mcp_port,
            path="/mcp",
        )
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()
