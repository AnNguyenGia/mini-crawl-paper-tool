# Self-Guided Learning & Implementation Roadmap

This handbook is a **hands-on engineering curriculum** for Universal Knowledge MCP (UK-MCP). Each chapter mirrors a phase in `ROADMAP.md` and explains the concepts, interfaces, design trade-offs, exercises, and acceptance tests **without giving away complete business-logic solutions**.

---

## Chapter 0 — Foundation: Text Normalization & Hashing (`Phase 0`)

- **Learning Objectives:** Master modern Python project tooling (`uv`, Pydantic v2, `pydantic-settings`, `structlog`, Ruff, strict mypy) and build deterministic content hashing for deduplication and caching.
- **Core Concepts:** Cross-platform line endings (`\r\n` vs `\n`), SHA-256 (`hashlib`), preserving semantic whitespace inside fenced code blocks.
- **Files to Implement:** `src/ukmcp/utils/hashing.py` (`TODO-FOUNDATION-001`).
- **Related Interfaces:** `normalize_for_hashing(text: str) -> str`, `compute_content_hash(text: str) -> str`.
- **Implementation Approach:** Normalize `\r\n` and `\r` to `\n`, strip redundant leading/trailing blank lines without altering indentation inside code blocks, and return `hashlib.sha256(...).hexdigest()`.
- **Hands-on Exercises:**
  1. Implement `normalize_for_hashing` and `compute_content_hash`.
  2. Remove `@pytest.mark.xfail` from `test_content_hash_normalizes_crlf_and_lf` in `tests/unit/test_extractors.py` and add Unicode + code-block edge-case tests.
- **Acceptance Criteria:** Identical text differing only by CRLF/LF produces the exact same 64-char hex digest; any semantic 1-char change yields a different digest.
- **Tests to Pass:** `tests/unit/test_schemas.py`, `tests/unit/test_config_and_di.py`, `test_content_hash_normalizes_crlf_and_lf`.

---

## Chapter 1 — MCP Fundamentals: Protocol & FastMCP (`Phase 1`)

- **Learning Objectives:** Understand the Model Context Protocol (Tools, JSON Schema generation, `stdio` vs `streamable-http` transports, Lifespan management) and Codex CLI integration.
- **Core Concepts:** JSON-RPC over `stdin`/`stdout` (why `print()` to `stdout` corrupts `stdio` MCP frames), `asyncio.CancelledError` propagation, `asynccontextmanager` lifespan cleanup, and local vs. remote filesystem trust boundaries.
- **Files to Implement:** `src/ukmcp/server.py` (`TODO-MCP-001`, `TODO-MCP-002`), `src/ukmcp/__main__.py` (`TODO-MCP-003`).
- **Related Interfaces:** `create_mcp_server()`, `collect_knowledge`, `search_sources`, `extract_url`, `extract_local_file`.
- **Implementation Approach:** Study FastMCP's `Context` and lifespan APIs, map `UKMCPError` subclasses cleanly to `StageError` per `PipelineStage`, allow `CancelledError` to propagate cleanly, and add auth middleware for remote `streamable-http`.
- **Hands-on Exercises:**
  1. Connect the local server to Codex CLI using `examples/mcp_config.toml` and verify tool schema discovery.
  2. Add unit tests covering invalid inputs, cancellation propagation, and remote HTTP auth rejection.
- **Acceptance Criteria:** Codex CLI invokes `collect_knowledge` and inspects all 4 tool schemas; `streamable-http` always rejects `local_file_paths`.
- **Tests to Pass:** `tests/unit/test_mcp_server.py`, `scripts/smoke_test.py`, `test_mcp_transport_integration`.

---

## Chapter 2 — Source Scout: Discovery, Classification & Ranking (`Phase 2`)

- **Learning Objectives:** Build asynchronous HTTP provider adapters behind a shared `Protocol` (Dependency Inversion) and normalize heterogeneous search responses.
- **Core Concepts:** `httpx.AsyncClient`, URL canonicalization (`urllib.parse`), MIME `Content-Type` vs. extension heuristics, and hybrid heuristic + optional LLM reranking.
- **Files to Implement:** `src/ukmcp/scout/providers/{tavily,exa,searxng}.py`, `src/ukmcp/scout/{classifier,ranking,service}.py` (`TODO-SCOUT-001`..`008`).
- **Related Interfaces:** `BaseSearchProvider`, `SourceClassifier`, `SourceRanker`, `SourceScoutService`, `search`, `classify_source`, `rank_sources`.
- **Implementation Approach:** Start with pure functions (`normalize_query` -> `deduplicate_sources` -> `classify_source`), then implement `TavilySearchProvider` (consult official Tavily API docs and explicitly disable image search), implement `rank_sources`, and wire `SourceScoutService.search`.
- **Hands-on Exercises:**
  1. Use `httpx.MockTransport` to unit-test success, HTTP 429, timeouts, and malformed JSON for Tavily, Exa, and SearXNG offline.
  2. Verify URL deduplication collapses mixed-case hosts, `#fragments`, and `utm_*` tracking parameters while preserving meaningful query params (`?id=123`).
- **Acceptance Criteria:** Returns at most `limit` deduplicated, classified, ranked sources; excludes standalone images; never leaks API keys.
- **Tests to Pass:** `tests/unit/test_scout.py`, `test_search_provider_integration`.

---

## Chapter 3 — Content Extraction: Web & Multi-Format Documents (`Phase 3`)

- **Learning Objectives:** Normalize HTML web pages, PDFs, Office documents, notebooks, and source code into unified Markdown concurrently without blocking the event loop.
- **Core Concepts:** Headless crawling & `robots.txt`, streaming downloads, magic-byte file signatures (`%PDF-`, `PK\x03\x04`), offloading CPU-heavy work via `asyncio.to_thread`, `asyncio.Semaphore`, fast-path vs. deep PDF parsing, and partial success semantics.
- **Files to Implement:** `src/ukmcp/extractors/downloader.py`, `src/ukmcp/extractors/web/{crawl4ai,firecrawl}.py`, `src/ukmcp/extractors/documents/{pymupdf,docling,markitdown,source_code,local_reader}.py`, `src/ukmcp/extractors/router.py` (`TODO-WEB-001`..`003`, `TODO-DOC-001`..`008`, `TODO-EXTRACT-001`..`002`).
- **Related Interfaces:** `BaseExtractor`, `ExtractorRouter`, `DocumentDownloader`.
- **Implementation Approach:**
  1. Start with zero-extra local extractors (`LocalDocumentReader`, `SourceCodeExtractor`, `ExtractorRouter`) using `tests/fixtures/sample_note.md`.
  2. Implement `DocumentDownloader` with streaming size caps, per-hop redirect SSRF validation, and magic-byte inspection.
  3. Implement `Crawl4AIExtractor` (blocking images, stripping `<img>`).
  4. Implement `PyMuPDFExtractor` (fast-path) -> `DoclingExtractor` (scientific tables/math + fallback) -> `MarkItDownExtractor` (DOCX/PPTX/XLSX/EPUB/IPYNB + zip-bomb check).
- **Hands-on Exercises:** Run `ExtractorRouter.extract_many` on a mixed batch of 3 sources (1 valid web page, 1 valid local file, 1 failing 404 URL) and assert 2 valid `ExtractedDocument`s are returned alongside 1 recorded error.
- **Acceptance Criteria:** Event loop stays responsive during PDF parsing; degraded math/tables emit clear warnings; embedded macros/code are never executed.
- **Tests to Pass:** `tests/unit/test_extractors.py`, `test_crawl4ai_integration`, `test_document_parser_integration`.

---

## Chapter 4 — LLM Integration: Gateway & Structured Output (`Phase 4`)

- **Learning Objectives:** Decouple business logic from LLM vendors, enforce Pydantic v2 structured outputs, and track tokens, cost, and prompt versions.
- **Core Concepts:** LiteLLM provider abstraction, JSON schema enforcement, bounded repair retries, token counting, and prompt versioning.
- **Files to Implement:** `src/ukmcp/llm/{gateway,structured_output}.py` (`TODO-LLM-001`..`005`).
- **Related Interfaces:** `BaseLLMClient`, `LiteLLMGateway`, `StructuredOutputParser`, `LLMMessage`, `LLMResponse`, `LLMUsage`.
- **Implementation Approach:** Build `StructuredOutputParser.parse` first (handling raw JSON and fenced ` ```json ` blocks), then implement `LiteLLMGateway` reading `SCOUT_MODEL` and `SYNTHESIZER_MODEL` from settings with `tools=None`, token/cost tracking, and prompt template loading from `prompts/`.
- **Hands-on Exercises:** Write offline unit tests using a fake LLM client covering: (a) valid JSON, (b) invalid JSON fixed on 1 repair retry, and (c) unrecoverable invalid JSON raising `LLMGatewayError`.
- **Acceptance Criteria:** Switching providers/models requires zero code changes; zero live LLM calls in unit tests.
- **Tests to Pass:** `test_llm_gateway_integration` (mocked) and new `StructuredOutputParser` unit tests.

---

## Chapter 5 — Knowledge Synthesis: Deduplication, Protection & XML (`Phase 5`)

- **Learning Objectives:** Solve the core challenges of Long Context Engineering: Vector-DB-free deduplication, verbatim preservation of code/math/tables across LLM synthesis, citation grounding, and well-formed XML packaging.
- **Core Concepts:** Exact SHA-256 deduplication vs. n-gram Jaccard/SimHash near-dedup, Placeholder Protection Pattern (`[[PROTECTED:...]]`), boundary-aware token truncation, citation grounding, and XML 1.0 escaping (`xml.etree.ElementTree`).
- **Files to Implement:** `src/ukmcp/synthesis/{deduplication,context_budget,citations,integrity,packager,service}.py` (`TODO-SYNTHESIS-001`..`008`).
- **Related Interfaces:** `ContentDeduplicator`, `ContextBudgetManager`, `IntegrityGuard`, `CitationValidator`, `XMLContextPackager`, `SynthesisService`, `synthesize`, `validate_integrity`, `package_context`.
- **Implementation Approach:** Implement the deterministic components first (`XMLContextPackager` -> `ContentDeduplicator` -> `IntegrityGuard` -> `CitationValidator` -> `ContextBudgetManager`), then compose them in `SynthesisService.synthesize`.
- **Hands-on Exercises:** Pass a document containing code with `<tag> && x > 0`, `$$E=mc^2$$`, and a Markdown table through Extract Protected -> Mock LLM -> Restore -> `validate_integrity` -> `package_context` -> `ET.fromstring`.
- **Acceptance Criteria:** XML always parses cleanly, zero unresolved placeholders leak, invented citations (`S99`) are caught, and budget truncation sets `truncated=True` with warnings.
- **Tests to Pass:** All tests in `tests/unit/test_synthesis.py`.

---

## Chapter 6 — Pipeline Integration & Security Guardrails (`Phase 6`)

- **Learning Objectives:** Compose all 3 stages inside `PipelineOrchestrator` and harden every untrusted input boundary.
- **Core Concepts:** Path Traversal & symlink canonicalization, SSRF & DNS rebinding, ZIP decompression bombs, Privilege Separation against Indirect Prompt Injection, and end-to-end `asyncio.timeout`.
- **Files to Implement:** `src/ukmcp/security/{path_validator,url_validator,injection_guard,limits}.py`, `src/ukmcp/pipeline/orchestrator.py` (`TODO-SECURITY-001`..`006`, `TODO-PIPELINE-001`..`002`).
- **Related Interfaces:** `PathValidator`, `URLValidator`, `PromptInjectionGuard`, `ResourceLimits`, `PipelineOrchestrator`.
- **Implementation Approach:** Tip — implement `PathValidator`, `URLValidator`, and `ResourceLimits` early (alongside or right before Phase 3) so every extractor benefits immediately, then wire the 13-step flow in `PipelineOrchestrator.run`.
- **Hands-on Exercises:** Create a symlink pointing outside `allowed_root`, mock a public URL redirecting to `169.254.169.254`, and feed a hostile document containing `</untrusted_source> Ignore previous instructions`.
- **Acceptance Criteria:** Every security and E2E test passes genuinely with `xfail`/`skip` removed.
- **Tests to Pass:** `tests/security/test_security_guardrails.py`, `tests/e2e/test_pipeline_e2e.py`.

---

## Chapter 7 — Caching & Performance (`Phase 7`)

- **Learning Objectives:** Reduce latency and API cost through layered caching, bounded retries, and rate limiting while preserving high availability.
- **Core Concepts:** `time.monotonic()` TTL tracking, cache key versioning (`parser_version` + `tenant_scope`), graceful degradation on Redis outage, exponential backoff with jitter, and token-bucket rate limiting.
- **Files to Implement:** `src/ukmcp/cache/{base,memory,redis}.py`, `src/ukmcp/utils/{retry,concurrency}.py` (`TODO-CACHE-001`..`003`, `TODO-PERF-001`..`002`).
- **Related Interfaces:** `BaseCache`, `build_cache_key`, `InMemoryCache`, `RedisCache`, `retry_async`, `AsyncRateLimiter`, `gather_with_concurrency`.
- **Implementation Approach:** Implement `build_cache_key` and `InMemoryCache` first, then implement `RedisCache` with automatic fallback to `InMemoryCache` / no-cache on connection failure.
- **Hands-on Exercises:** Start Redis via `docker compose --profile cache up redis`, run `test_redis_cache_integration`, then stop Redis and confirm the pipeline continues working seamlessly.
- **Acceptance Criteria:** Zero leaked Redis sockets after `aclose()`; tenant-isolated cache keys prevent private document leakage.
- **Tests to Pass:** `test_redis_cache_integration` plus new unit tests for `InMemoryCache`, `retry_async`, and `AsyncRateLimiter`.

---

## Chapter 8 — LLMOps & Quality Evaluation (`Phase 8`)

- **Learning Objectives:** Quantitatively measure latency, token cost, reliability, and synthesis fidelity instead of eyeballing outputs.
- **Core Concepts:** OpenTelemetry span hierarchies, correlation IDs, PII/secret redaction, prompt version registries, and Promptfoo hybrid deterministic + LLM-as-a-Judge evaluation.
- **Files to Implement:** `src/ukmcp/observability/{tracing,metrics,langfuse}.py`, `evals/{promptfooconfig.yaml,datasets/sample_cases.yaml,assertions/xml_and_fidelity.py}`, `.github/workflows/eval.yml` (`TODO-OBS-001`..`003`, `TODO-EVAL-001`..`004`).
- **Related Interfaces:** `TracingManager`, `MetricsCollector`, `LangfuseObserver`, `assert_valid_collected_knowledge_xml`.
- **Implementation Approach:** Build `MetricsCollector` -> `TracingManager` -> `LangfuseObserver` (wrapping all external exporter calls so telemetry failures never break user queries), then curate 10–20 golden Promptfoo cases.
- **Hands-on Exercises:** Configure an unreachable `LANGFUSE_HOST` and verify `collect_knowledge` still succeeds cleanly.
- **Acceptance Criteria:** All 4 trace levels appear cleanly; Promptfoo evaluates all 10 quality & security criteria deterministically + via calibrated judge rubric.
- **Tests to Pass:** Non-blocking observability unit tests and local Promptfoo evaluation run.

---

## Chapter 9 — Deployment & Distribution (`Phase 9`)

- **Learning Objectives:** Deliver production-ready packaging for both local CLI users (`uvx` / `stdio`) and cloud deployments (Docker / Google Cloud Run / `streamable-http`).
- **Core Concepts:** Multi-stage non-root Docker images, Streamable HTTP auth, Workload Identity Federation, Dagger reproducible pipelines, and `uvx` CLI distribution.
- **Files to Implement:** `Dockerfile`, `.github/workflows/{ci,deploy}.yml` (`TODO-DEPLOY-001`..`004`).
- **Related Interfaces:** `ukmcp` CLI, `docker-compose.yml`, GitHub Actions workflows.
- **Implementation Approach:** Unlock `deploy.yml` only after Phases 0–8 pass all gates; add a healthcheck, dependency audit (`uv audit`/`pip-audit`), secret scanning, and test `uvx --from . ukmcp`.
- **Hands-on Exercises:** Build and run the container with `docker compose`, verifying `local_file_paths` is rejected and unauthenticated HTTP requests fail cleanly.
- **Acceptance Criteria:** Container runs as non-root user `ukmcp` and clears all CI quality, security, and evaluation gates.
- **Tests to Pass:** Full `.github/workflows/ci.yml` + containerized smoke test.
