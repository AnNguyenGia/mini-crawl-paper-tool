"""FastMCP server definition, lifespan management, and MCP tool registration.

Supports both:
- `stdio` transport for local Codex CLI / AI Agent usage.
- `streamable-http` transport for remote deployments.

Unimplemented tools explicitly report `not_implemented` status with the linked
TODO ID rather than returning fabricated data.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastmcp import FastMCP
from pydantic import ValidationError

from ukmcp import __version__
from ukmcp.config import AppSettings, get_settings
from ukmcp.dependencies import AppContainer, build_container
from ukmcp.observability.logging import configure_logging, get_logger
from ukmcp.schemas.request import CollectKnowledgeRequest
from ukmcp.schemas.response import (
    CollectKnowledgeResponse,
    PipelineStage,
    ResponseStatus,
    StageError,
)
from ukmcp.schemas.source import Source, SourceType

logger = get_logger(__name__)


def create_mcp_server(settings: AppSettings | None = None) -> FastMCP:
    """Create and configure the Universal Knowledge MCP server instance.

    Args:
        settings: Optional preloaded `AppSettings` (defaults to `get_settings()`).

    Returns:
        Configured `FastMCP` server with registered tools and lifespan hooks.
    """
    active_settings = settings or get_settings()
    container_holder: dict[str, AppContainer] = {}

    @asynccontextmanager
    async def server_lifespan(_server: FastMCP) -> AsyncIterator[dict[str, Any]]:
        """Manage startup dependency wiring and deterministic teardown cleanup."""
        configure_logging(
            active_settings.log_level,
            json_output=(active_settings.app_env == "production"),
        )
        container = build_container(active_settings)
        container_holder["container"] = container
        logger.info(
            "ukmcp.server.starting",
            version=__version__,
            env=active_settings.app_env,
            transport=active_settings.mcp_transport,
            local_file_access=active_settings.allow_local_file_access,
        )
        try:
            yield {"container": container, "settings": active_settings}
        finally:
            await container.aclose()
            container_holder.pop("container", None)
            logger.info("ukmcp.server.stopped")

    def _get_container() -> AppContainer:
        """Return active lifespan container or lazily build one for direct tool testing."""
        if "container" not in container_holder:
            container_holder["container"] = build_container(active_settings)
        return container_holder["container"]

    mcp = FastMCP(
        name="universal-knowledge-mcp",
        instructions=(
            "Universal Knowledge MCP (UK-MCP) collects, normalizes, and synthesizes "
            "web pages, remote documents, and authorized local files into structured "
            "XML Long Context with citations. Standalone image crawling is out of scope."
        ),
        lifespan=server_lifespan,
    )

    @mcp.tool()
    async def collect_knowledge(
        query: str,
        local_file_paths: list[str] | None = None,
        urls: list[str] | None = None,
        max_sources: int = 10,
        max_context_tokens: int = 30000,
        enable_web_search: bool = True,
    ) -> CollectKnowledgeResponse:
        """Collect, normalize, and synthesize knowledge into structured XML Long Context.

        Args:
            query: Research question or topic for knowledge collection.
            local_file_paths: Optional local document paths (allowed only in stdio/authorized mode).
            urls: Optional explicit HTTP/HTTPS URLs to extract directly.
            max_sources: Maximum number of sources to select and extract.
            max_context_tokens: Upper token budget for the synthesized Long Context.
            enable_web_search: Whether to run STEP 1 (Source Scout) web search.

        Returns:
            `CollectKnowledgeResponse` with structured XML context, citations, metrics,
            or explicit `not_implemented` / error details.
        """
        # TODO[MCP-001]: Harden MCP tool execution with cancellation handling, structured
        # stage error mapping, and remote streamable-http authentication checks (MCP-003).
        try:
            request = CollectKnowledgeRequest(
                query=query,
                local_file_paths=local_file_paths or [],
                urls=urls or [],
                max_sources=min(max_sources, active_settings.max_sources),
                max_context_tokens=min(max_context_tokens, active_settings.max_context_tokens),
                enable_web_search=enable_web_search,
                timeout_seconds=active_settings.request_timeout_seconds,
            )
        except ValidationError as exc:
            return CollectKnowledgeResponse(
                request_id="invalid-request",
                status=ResponseStatus.FAILED,
                errors=[
                    StageError(
                        stage=PipelineStage.VALIDATE_REQUEST,
                        error_type="ValidationError",
                        message=str(exc),
                    )
                ],
            )

        if request.local_file_paths and not active_settings.allow_local_file_access:
            return CollectKnowledgeResponse(
                request_id=request.request_id,
                status=ResponseStatus.FAILED,
                errors=[
                    StageError(
                        stage=PipelineStage.VALIDATE_REQUEST,
                        error_type="PathSecurityError",
                        message=(
                            "Local file access is disabled in remote transport mode "
                            f"({active_settings.mcp_transport})."
                        ),
                    )
                ],
            )

        container = _get_container()
        try:
            return await container.orchestrator.run(request)
        except NotImplementedError as exc:
            todo_id = str(exc) or "TODO-PIPELINE-001"
            return CollectKnowledgeResponse(
                request_id=request.request_id,
                status=ResponseStatus.NOT_IMPLEMENTED,
                context=None,
                errors=[
                    StageError(
                        stage=PipelineStage.VALIDATE_REQUEST,
                        error_type="NotImplementedError",
                        message=(
                            f"Pipeline business logic is not implemented yet ({todo_id}). "
                            "Implement modules step-by-step following TODO.md and "
                            "docs/learning_roadmap.md."
                        ),
                    )
                ],
                warnings=["UK-MCP is running in project template mode; no fake data returned."],
            )

    @mcp.tool()
    async def search_sources(
        query: str,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Auxiliary debugging tool for STEP 1 (Source Scout) discovery and ranking.

        Args:
            query: Search query string.
            limit: Maximum number of candidate sources to return.
        """
        # TODO[MCP-002]: Wire structured response schema and telemetry for auxiliary MCP tools.
        container = _get_container()
        try:
            sources = await container.scout_service.search(query=query, limit=limit)
            return {
                "status": ResponseStatus.SUCCESS.value,
                "sources": [source.model_dump(mode="json") for source in sources],
            }
        except NotImplementedError as exc:
            return {
                "status": ResponseStatus.NOT_IMPLEMENTED.value,
                "todo_id": str(exc) or "TODO-SCOUT-008",
                "message": f"search_sources is not implemented yet ({exc}).",
                "sources": [],
            }

    @mcp.tool()
    async def extract_url(url: str) -> dict[str, Any]:
        """Auxiliary debugging tool for STEP 2 single-URL extraction (web or remote document).

        Args:
            url: HTTP/HTTPS URL to validate, classify, and extract as Markdown.
        """
        # TODO[MCP-002]: Run URLValidator + SourceClassifier + ExtractorRouter for single URLs.
        container = _get_container()
        try:
            await container.url_validator.validate_url(url)
            source = Source(url=url, source_type=SourceType.WEB_HTML)
            extractor = container.extractor_router.resolve(source)
            document = await extractor.extract(source)
            return {
                "status": ResponseStatus.SUCCESS.value,
                "document": document.model_dump(mode="json"),
            }
        except NotImplementedError as exc:
            return {
                "status": ResponseStatus.NOT_IMPLEMENTED.value,
                "todo_id": str(exc) or "TODO-WEB-001",
                "message": f"extract_url is not implemented yet ({exc}).",
                "document": None,
            }

    @mcp.tool()
    async def extract_local_file(file_path: str) -> dict[str, Any]:
        """Auxiliary debugging tool for STEP 2 local document extraction (stdio mode only).

        Args:
            file_path: Path to a document strictly inside `ALLOWED_LOCAL_ROOTS`.
        """
        # TODO[MCP-002]: Enforce local root validation, classify file type, and dispatch extractor.
        if not active_settings.allow_local_file_access:
            return {
                "status": ResponseStatus.FAILED.value,
                "error_type": "PathSecurityError",
                "message": (
                    "extract_local_file is disabled when MCP_TRANSPORT="
                    f"{active_settings.mcp_transport}."
                ),
                "document": None,
            }

        container = _get_container()
        try:
            source = container.local_reader.build_local_source(file_path)
            extractor = container.extractor_router.resolve(source)
            document = await extractor.extract(source)
            return {
                "status": ResponseStatus.SUCCESS.value,
                "document": document.model_dump(mode="json"),
            }
        except NotImplementedError as exc:
            return {
                "status": ResponseStatus.NOT_IMPLEMENTED.value,
                "todo_id": str(exc) or "TODO-DOC-007",
                "message": f"extract_local_file is not implemented yet ({exc}).",
                "document": None,
            }

    return mcp


mcp = create_mcp_server()
