"""Linear Pipeline Orchestrator coordinating STEP 1, STEP 2, and STEP 3.

Architecture choice:
    Explicit linear pipeline (Modular Monolith) rather than a complex multi-agent
    graph framework (e.g. LangGraph). This keeps latency, failure modes, token
    budgets, and security boundaries predictable and easy to test.
"""

from __future__ import annotations

from ukmcp.extractors.documents.local_reader import LocalDocumentReader
from ukmcp.extractors.router import ExtractorRouter
from ukmcp.observability.langfuse import LangfuseObserver
from ukmcp.observability.tracing import TracingManager
from ukmcp.schemas.request import CollectKnowledgeRequest
from ukmcp.schemas.response import CollectKnowledgeResponse
from ukmcp.schemas.source import Source
from ukmcp.scout.service import SourceScoutService
from ukmcp.security.url_validator import URLValidator
from ukmcp.synthesis.service import SynthesisService


class PipelineOrchestrator:
    """Coordinates the end-to-end linear knowledge collection pipeline."""

    def __init__(
        self,
        *,
        scout_service: SourceScoutService,
        extractor_router: ExtractorRouter,
        local_reader: LocalDocumentReader,
        synthesis_service: SynthesisService,
        url_validator: URLValidator,
        tracing: TracingManager,
        langfuse: LangfuseObserver,
    ) -> None:
        self._scout_service = scout_service
        self._extractor_router = extractor_router
        self._local_reader = local_reader
        self._synthesis_service = synthesis_service
        self._url_validator = url_validator
        self._tracing = tracing
        self._langfuse = langfuse

    async def collect_explicit_sources(
        self,
        request: CollectKnowledgeRequest,
    ) -> list[Source]:
        """Validate and convert explicit `local_file_paths` and `urls` into `Source` objects.

        Args:
            request: Validated `CollectKnowledgeRequest`.

        Returns:
            List of validated explicit `Source` records ready for classification/extraction.
        """
        # TODO[PIPELINE-002]: Build explicit local and URL sources with security validation.
        #
        # Implementation steps:
        # 1. For each path in `request.local_file_paths`, validate via
        #    `self._local_reader.build_local_source(path)`.
        # 2. For each URL in `request.urls`, validate via
        #    `await self._url_validator.validate_url(url)` and construct a `Source(url=...)`.
        # 3. Record per-item validation errors cleanly without exposing raw server paths/secrets.
        _ = request
        raise NotImplementedError("TODO-PIPELINE-002")

    async def run(
        self,
        request: CollectKnowledgeRequest,
    ) -> CollectKnowledgeResponse:
        """Execute the full linear knowledge collection pipeline for a request.

        Args:
            request: Validated `CollectKnowledgeRequest`.

        Returns:
            `CollectKnowledgeResponse` containing packaged Long Context, metrics, warnings,
            and structured stage errors.
        """
        # TODO[PIPELINE-001]: Implement the 13-step linear PipelineOrchestrator flow.
        #
        # Learning objectives:
        # - Orchestrate a deterministic multi-stage async pipeline with partial-success semantics.
        # - Bind correlation IDs, enforce an end-to-end timeout (`asyncio.timeout`), and collect
        #   per-stage latency/token/cost metrics.
        #
        # Implementation steps:
        # 1. Validate request constraints and enforce overall `request.timeout_seconds`.
        # 2. Initialize `PipelineRunContext`, correlation logging (`bind_correlation_id`),
        #    and top-level `collect_knowledge` trace span.
        # 3. Collect explicit local sources and explicit URLs via `collect_explicit_sources`.
        # 4. Run STEP 1 (`self._scout_service.search`) ONLY if `request.enable_web_search` is True;
        #    skip Source Scout completely for local-only or direct-URL-only requests.
        # 5. Merge and deduplicate explicit + discovered sources, respecting `request.max_sources`.
        # 6. Run STEP 2 (`self._extractor_router.extract_many`) honoring `enable_web_crawl`
        #    and `enable_document_parsing` flags.
        # 7. Collect per-source extraction errors and update `successful_sources`/`failed_sources`.
        # 8. If zero usable documents were extracted, return `ResponseStatus.FAILED` cleanly.
        # 9. Run STEP 3 (`self._synthesis_service.synthesize`) within `request.max_context_tokens`.
        # 10. Validate `KnowledgeContext` integrity and citation grounding.
        # 11. Ensure `<collected_knowledge>` XML packaging is attached to `context.packaged_xml`.
        # 12. Finalize `PipelineMetrics` (latencies, tokens, cost, cache hits) and emit telemetry.
        # 13. Return `CollectKnowledgeResponse` with `SUCCESS` or `PARTIAL_SUCCESS`.
        #
        # Acceptance criteria:
        # - Supports web-only, local-only, direct-URL-only, and hybrid requests.
        # - Survives partial source extraction failures without crashing the whole request.
        # - Respects cancellation (`asyncio.CancelledError`) and request timeout cleanly.
        _ = request
        raise NotImplementedError("TODO-PIPELINE-001")
