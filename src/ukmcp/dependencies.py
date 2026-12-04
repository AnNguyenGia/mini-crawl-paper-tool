"""Dependency Injection (DI) container wiring all UK-MCP modules via Dependency Inversion.

This boilerplate module IS implemented so configuration, shared HTTP clients,
validators, provider adapters, extractors, and services can be composed cleanly
at startup and torn down deterministically during MCP server lifespan shutdown.
"""

from __future__ import annotations

from dataclasses import dataclass

import httpx

from ukmcp.cache.base import BaseCache
from ukmcp.cache.memory import InMemoryCache
from ukmcp.cache.redis import RedisCache
from ukmcp.config import AppSettings
from ukmcp.extractors.base import BaseExtractor
from ukmcp.extractors.documents.docling import DoclingExtractor
from ukmcp.extractors.documents.local_reader import LocalDocumentReader
from ukmcp.extractors.documents.markitdown import MarkItDownExtractor
from ukmcp.extractors.documents.pymupdf import PyMuPDFExtractor
from ukmcp.extractors.documents.source_code import SourceCodeExtractor
from ukmcp.extractors.downloader import DocumentDownloader
from ukmcp.extractors.router import ExtractorRouter
from ukmcp.extractors.web.crawl4ai import Crawl4AIExtractor
from ukmcp.llm.gateway import LiteLLMGateway
from ukmcp.observability.langfuse import LangfuseObserver
from ukmcp.observability.tracing import TracingManager
from ukmcp.pipeline.orchestrator import PipelineOrchestrator
from ukmcp.schemas.source import SourceType
from ukmcp.scout.classifier import SourceClassifier
from ukmcp.scout.providers.base import BaseSearchProvider
from ukmcp.scout.providers.exa import ExaSearchProvider
from ukmcp.scout.providers.searxng import SearXNGSearchProvider
from ukmcp.scout.providers.tavily import TavilySearchProvider
from ukmcp.scout.ranking import SourceRanker
from ukmcp.scout.service import SourceScoutService
from ukmcp.security.injection_guard import PromptInjectionGuard
from ukmcp.security.limits import ResourceLimits
from ukmcp.security.path_validator import PathValidator
from ukmcp.security.url_validator import URLValidator
from ukmcp.synthesis.citations import CitationValidator
from ukmcp.synthesis.context_budget import ContextBudgetManager
from ukmcp.synthesis.deduplication import ContentDeduplicator
from ukmcp.synthesis.integrity import IntegrityGuard
from ukmcp.synthesis.packager import XMLContextPackager
from ukmcp.synthesis.service import SynthesisService


@dataclass(slots=True)
class AppContainer:
    """Application-scoped dependency container managed by the MCP server lifespan."""

    settings: AppSettings
    http_client: httpx.AsyncClient
    path_validator: PathValidator
    url_validator: URLValidator
    injection_guard: PromptInjectionGuard
    limits: ResourceLimits
    cache: BaseCache | None
    search_provider: BaseSearchProvider
    llm_gateway: LiteLLMGateway
    scout_service: SourceScoutService
    local_reader: LocalDocumentReader
    extractor_router: ExtractorRouter
    synthesis_service: SynthesisService
    tracing: TracingManager
    langfuse: LangfuseObserver
    orchestrator: PipelineOrchestrator

    async def aclose(self) -> None:
        """Release network clients, cache pools, and flush telemetry on shutdown."""
        await self.http_client.aclose()
        if isinstance(self.cache, RedisCache):
            await self.cache.aclose()
        self.langfuse.flush()


def _build_search_provider(
    settings: AppSettings,
    http_client: httpx.AsyncClient,
) -> BaseSearchProvider:
    """Instantiate the configured search provider without hardcoding credentials."""
    if settings.search_provider == "exa":
        return ExaSearchProvider(
            api_key=settings.exa_api_key.get_secret_value() if settings.exa_api_key else None,
            http_client=http_client,
        )
    if settings.search_provider == "searxng":
        return SearXNGSearchProvider(
            base_url=settings.searxng_base_url,
            http_client=http_client,
        )
    return TavilySearchProvider(
        api_key=settings.tavily_api_key.get_secret_value() if settings.tavily_api_key else None,
        http_client=http_client,
    )


def _build_cache(settings: AppSettings) -> BaseCache | None:
    """Build optional cache layer (returns None when caching is disabled)."""
    if not settings.cache_enabled:
        return None
    memory_fallback = InMemoryCache()
    if settings.redis_url:
        return RedisCache(redis_url=settings.redis_url, fallback=memory_fallback)
    return memory_fallback


def build_container(settings: AppSettings) -> AppContainer:
    """Wire all UK-MCP dependencies from validated `AppSettings`.

    No external network connections, paid API calls, or Redis connections are
    opened eagerly here so the template starts cleanly offline.
    """
    http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(float(settings.request_timeout_seconds)),
        follow_redirects=False,
    )

    path_validator = PathValidator(
        allowed_roots=settings.resolved_allowed_local_roots(),
        allow_local_access=settings.allow_local_file_access,
    )
    url_validator = URLValidator()
    injection_guard = PromptInjectionGuard()
    limits = ResourceLimits(
        max_file_size_mb=settings.max_file_size_mb,
        max_pdf_pages=settings.max_pdf_pages,
        max_sources=settings.max_sources,
        request_timeout_seconds=settings.request_timeout_seconds,
    )

    cache = _build_cache(settings)
    search_provider = _build_search_provider(settings, http_client)

    llm_gateway = LiteLLMGateway(
        provider=settings.llm_provider,
        api_key=settings.llm_api_key.get_secret_value() if settings.llm_api_key else None,
        scout_model=settings.scout_model,
        synthesizer_model=settings.synthesizer_model,
    )

    classifier = SourceClassifier(http_client=http_client)
    ranker = SourceRanker(llm_client=llm_gateway)
    scout_service = SourceScoutService(
        search_provider=search_provider,
        classifier=classifier,
        ranker=ranker,
        cache=cache,
    )

    downloader = DocumentDownloader(
        url_validator=url_validator,
        limits=limits,
        http_client=http_client,
    )
    web_extractor = Crawl4AIExtractor(url_validator=url_validator)
    pymupdf_extractor = PyMuPDFExtractor(
        path_validator=path_validator,
        downloader=downloader,
        limits=limits,
    )
    docling_extractor = DoclingExtractor(
        path_validator=path_validator,
        downloader=downloader,
        limits=limits,
    )
    markitdown_extractor = MarkItDownExtractor(
        path_validator=path_validator,
        downloader=downloader,
        limits=limits,
    )
    source_code_extractor = SourceCodeExtractor(
        path_validator=path_validator,
        downloader=downloader,
        limits=limits,
    )
    local_reader = LocalDocumentReader(
        path_validator=path_validator,
        limits=limits,
    )

    # Default extractor mapping (PyMuPDF fast-path vs Docling deep PDF can be refined in Phase 3)
    extractor_map: dict[SourceType, BaseExtractor] = {
        SourceType.WEB_HTML: web_extractor,
        SourceType.PDF: docling_extractor,
        SourceType.DOCX: markitdown_extractor,
        SourceType.PPTX: markitdown_extractor,
        SourceType.XLSX: markitdown_extractor,
        SourceType.EPUB: markitdown_extractor,
        SourceType.IPYNB: markitdown_extractor,
        SourceType.CSV: source_code_extractor,
        SourceType.SOURCE_CODE: source_code_extractor,
        SourceType.STRUCTURED_DATA: source_code_extractor,
        SourceType.MARKDOWN: local_reader,
        SourceType.TEXT: local_reader,
    }
    _ = pymupdf_extractor  # Available for PDF fast-path routing in TODO-DOC-003 / TODO-EXTRACT-001.

    extractor_router = ExtractorRouter(
        extractors=extractor_map,
        max_web_concurrency=settings.max_web_concurrency,
        max_document_concurrency=settings.max_document_concurrency,
    )

    synthesis_service = SynthesisService(
        llm_client=llm_gateway,
        deduplicator=ContentDeduplicator(),
        budget_manager=ContextBudgetManager(),
        integrity_guard=IntegrityGuard(),
        citation_validator=CitationValidator(),
        packager=XMLContextPackager(),
    )

    tracing = TracingManager(enabled=settings.otel_enabled)
    langfuse = LangfuseObserver(
        enabled=settings.langfuse_enabled,
        public_key=(
            settings.langfuse_public_key.get_secret_value()
            if settings.langfuse_public_key
            else None
        ),
        secret_key=(
            settings.langfuse_secret_key.get_secret_value()
            if settings.langfuse_secret_key
            else None
        ),
        host=settings.langfuse_host,
        eval_sample_rate=settings.eval_sample_rate,
    )

    orchestrator = PipelineOrchestrator(
        scout_service=scout_service,
        extractor_router=extractor_router,
        local_reader=local_reader,
        synthesis_service=synthesis_service,
        url_validator=url_validator,
        tracing=tracing,
        langfuse=langfuse,
    )

    return AppContainer(
        settings=settings,
        http_client=http_client,
        path_validator=path_validator,
        url_validator=url_validator,
        injection_guard=injection_guard,
        limits=limits,
        cache=cache,
        search_provider=search_provider,
        llm_gateway=llm_gateway,
        scout_service=scout_service,
        local_reader=local_reader,
        extractor_router=extractor_router,
        synthesis_service=synthesis_service,
        tracing=tracing,
        langfuse=langfuse,
        orchestrator=orchestrator,
    )
