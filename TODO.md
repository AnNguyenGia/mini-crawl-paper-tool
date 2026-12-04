# TODO Registry — Universal Knowledge MCP (UK-MCP)

Every `TODO` below has a **unique ID** linked 1-to-1 with `# TODO[...]` comments and `raise NotImplementedError("TODO-...")` statements in the codebase. Only check off `[x]` after implementing the module, removing `xfail`/`skip` from its tests, and passing `ruff`, `mypy`, and `pytest`.

---

## Phase 0 — Foundation (1 TODO)

- [x] `TODO-FOUNDATION-001` — `src/ukmcp/utils/hashing.py`: Implement `normalize_for_hashing()` and `compute_content_hash()` (CRLF/LF line-ending normalization and SHA-256 hex digest).

## Phase 1 — MCP Fundamentals (3 TODOs)

- [ ] `TODO-MCP-001` — `src/ukmcp/server.py`: Complete cancellation handling (`asyncio.CancelledError`), per-stage error mapping, and telemetry in `collect_knowledge`.
- [ ] `TODO-MCP-002` — `src/ukmcp/server.py`: Complete response schemas and full classifier/validator wiring for auxiliary tools (`search_sources`, `extract_url`, `extract_local_file`).
- [ ] `TODO-MCP-003` — `src/ukmcp/__main__.py`: Add bearer-token / OAuth authentication middleware for remote `streamable-http` mode and verify Codex CLI integration.

## Phase 2 — Source Scout (8 TODOs)

- [ ] `TODO-SCOUT-001` — `src/ukmcp/scout/providers/tavily.py`: Integrate Tavily Search API (async HTTPX, image search disabled, normalized to `Source`).
- [ ] `TODO-SCOUT-002` — `src/ukmcp/scout/providers/exa.py`: Integrate Exa Search API behind the same `BaseSearchProvider` protocol.
- [ ] `TODO-SCOUT-003` — `src/ukmcp/scout/providers/searxng.py`: Integrate self-hosted SearXNG (filtering out image/video categories).
- [ ] `TODO-SCOUT-004` — `src/ukmcp/scout/classifier.py`: Classify `SourceType` combining MIME `Content-Type` (safe HTTP HEAD) and file extension heuristics.
- [ ] `TODO-SCOUT-005` — `src/ukmcp/scout/ranking.py`, `prompts/source_ranking.md`: Rank candidate sources by relevance and credibility (heuristics + optional Scout LLM).
- [ ] `TODO-SCOUT-006` — `src/ukmcp/scout/service.py`: Implement `normalize_query()` preserving technical identifiers and mathematical terms.
- [ ] `TODO-SCOUT-007` — `src/ukmcp/scout/service.py`: Implement `deduplicate_sources()` using URL canonicalization (host casing, fragments, `utm_*` params).
- [ ] `TODO-SCOUT-008` — `src/ukmcp/scout/service.py`: Wire the end-to-end `SourceScoutService.search()` flow with optional caching.

## Phase 3 — Content Extraction (13 TODOs)

- [ ] `TODO-WEB-001` — `src/ukmcp/extractors/web/crawl4ai.py`: Integrate Crawl4AI (block images/ads/nav chrome, respect `robots.txt`, timeouts, HTML-to-Markdown).
- [ ] `TODO-WEB-002` — `src/ukmcp/extractors/web/crawl4ai.py`: Implement `clean_markdown()` stripping `<img>`/`![alt](...)` while preserving code, tables, and links.
- [ ] `TODO-WEB-003` — `src/ukmcp/extractors/web/firecrawl.py`: Integrate optional `FirecrawlExtractor` implementing `BaseExtractor`.
- [ ] `TODO-DOC-001` — `src/ukmcp/extractors/downloader.py`: Stream remote document downloads with per-redirect SSRF validation and byte limits.
- [ ] `TODO-DOC-002` — `src/ukmcp/extractors/downloader.py`: Implement magic-byte file signature inspection (PDF, OOXML/ZIP, rejecting spoofed files and standalone images).
- [ ] `TODO-DOC-003` — `src/ukmcp/extractors/documents/pymupdf.py`: Implement fast-path PDF extraction via PyMuPDF4LLM (`asyncio.to_thread`, page markers, scanned-PDF detection).
- [ ] `TODO-DOC-004` — `src/ukmcp/extractors/documents/docling.py`: Implement Docling extraction for scientific PDFs, complex tables, and formulas with fidelity warnings.
- [ ] `TODO-DOC-005` — `src/ukmcp/extractors/documents/markitdown.py`: Implement MarkItDown extraction for DOCX, PPTX, XLSX, EPUB, and IPYNB with zip-bomb protection.
- [ ] `TODO-DOC-006` — `src/ukmcp/extractors/documents/source_code.py`: Implement safe extraction for source code, CSV, and JSON/YAML/TOML with line ranges (never executing code).
- [ ] `TODO-DOC-007` — `src/ukmcp/extractors/documents/local_reader.py`: Implement `build_local_source()` with canonical path and file size validation.
- [ ] `TODO-DOC-008` — `src/ukmcp/extractors/documents/local_reader.py`: Implement `LocalDocumentReader.extract()` for Markdown and plain text files.
- [ ] `TODO-EXTRACT-001` — `src/ukmcp/extractors/router.py`: Implement `ExtractorRouter.resolve()` with format dispatch and fallback strategy.
- [ ] `TODO-EXTRACT-002` — `src/ukmcp/extractors/router.py`: Implement `ExtractorRouter.extract_many()` with separate web/document semaphores and partial success.

## Phase 4 — LLM Integration (5 TODOs)

- [ ] `TODO-LLM-001` — `src/ukmcp/llm/gateway.py`: Implement `LiteLLMGateway.complete()` (retry, timeout, fallback models, tools disabled, token/cost accounting).
- [ ] `TODO-LLM-002` — `src/ukmcp/llm/gateway.py`: Implement `generate_structured()` with Pydantic v2 validation and at most 1 bounded repair retry.
- [ ] `TODO-LLM-003` — `src/ukmcp/llm/gateway.py`: Implement model-aware `count_tokens()` with deterministic offline fallback.
- [ ] `TODO-LLM-004` — `src/ukmcp/llm/gateway.py`, `prompts/source_scout.md`: Implement `load_prompt_template()` for versioned prompts.
- [ ] `TODO-LLM-005` — `src/ukmcp/llm/structured_output.py`: Implement `StructuredOutputParser.parse()` to extract and validate JSON from fenced/raw LLM outputs.

## Phase 5 — Knowledge Synthesis (8 TODOs)

- [ ] `TODO-SYNTHESIS-001` — `src/ukmcp/synthesis/deduplication.py`: Implement exact deduplication via `content_hash`.
- [ ] `TODO-SYNTHESIS-002` — `src/ukmcp/synthesis/deduplication.py`: Implement local semantic/near-duplicate deduplication without a Vector Database (SimHash / MinHash / n-gram Jaccard).
- [ ] `TODO-SYNTHESIS-003` — `src/ukmcp/synthesis/context_budget.py`: Implement token estimation and boundary-aware truncation within `max_context_tokens`.
- [ ] `TODO-SYNTHESIS-004` — `src/ukmcp/synthesis/citations.py`: Build canonical citation registry (`S1`, `S2`, ...) and validate grounded citations.
- [ ] `TODO-SYNTHESIS-005` — `src/ukmcp/synthesis/integrity.py`: Extract and restore verbatim Protected Blocks (code, math, tables) across LLM synthesis.
- [ ] `TODO-SYNTHESIS-006` — `src/ukmcp/synthesis/integrity.py`: Implement `validate_integrity()` verifying zero leaked placeholders, verbatim blocks, and citation grounding.
- [ ] `TODO-SYNTHESIS-007` — `src/ukmcp/synthesis/packager.py`: Implement `<collected_knowledge>` XML serialization via `xml.etree.ElementTree` with safe escaping.
- [ ] `TODO-SYNTHESIS-008` — `src/ukmcp/synthesis/service.py`, `prompts/synthesizer.md`: Wire the full STEP 3 `SynthesisService.synthesize()` pipeline and contradiction reporting.

## Phase 6 — Pipeline Integration & Security (8 TODOs)

- [ ] `TODO-PIPELINE-001` — `src/ukmcp/pipeline/orchestrator.py`: Implement the 13-step linear flow in `PipelineOrchestrator.run()`.
- [ ] `TODO-PIPELINE-002` — `src/ukmcp/pipeline/orchestrator.py`: Implement `collect_explicit_sources()` validating explicit `local_file_paths` and `urls`.
- [ ] `TODO-SECURITY-001` — `src/ukmcp/security/path_validator.py`: Enforce canonical path containment, symlink escape checks, and remote HTTP local-file blocking.
- [ ] `TODO-SECURITY-002` — `src/ukmcp/security/url_validator.py`: Enforce SSRF protection (disallowed schemes, loopback, RFC1918, link-local, cloud metadata endpoints).
- [ ] `TODO-SECURITY-003` — `src/ukmcp/security/url_validator.py`: Re-validate redirect targets per hop and mitigate DNS rebinding.
- [ ] `TODO-SECURITY-004` — `src/ukmcp/security/injection_guard.py`: Implement `frame_untrusted_content()` isolating untrusted text and preventing delimiter breakout.
- [ ] `TODO-SECURITY-005` — `src/ukmcp/security/injection_guard.py`: Implement advisory `scan_suspicious_patterns()` for indirect prompt-injection warnings.
- [ ] `TODO-SECURITY-006` — `src/ukmcp/security/limits.py`: Enforce file size, PDF page count, and ZIP/OOXML decompression-bomb limits.

## Phase 7 — Caching & Performance (5 TODOs)

- [ ] `TODO-CACHE-001` — `src/ukmcp/cache/base.py`: Implement `build_cache_key()` incorporating namespace, hash, `parser_version`, and `tenant_scope`.
- [ ] `TODO-CACHE-002` — `src/ukmcp/cache/memory.py`: Implement `InMemoryCache` with `time.monotonic()` TTL expiration and `max_entries` eviction.
- [ ] `TODO-CACHE-003` — `src/ukmcp/cache/redis.py`: Implement async `RedisCache` with graceful fallback on outage and clean pool shutdown.
- [ ] `TODO-PERF-001` — `src/ukmcp/utils/retry.py`: Implement `retry_async()` with exponential backoff, jitter, and cancellation propagation.
- [ ] `TODO-PERF-002` — `src/ukmcp/utils/concurrency.py`: Implement `AsyncRateLimiter` and `gather_with_concurrency()`.

## Phase 8 — LLMOps (7 TODOs)

- [ ] `TODO-OBS-001` — `src/ukmcp/observability/tracing.py`: Integrate OpenTelemetry / OpenLLMetry matching the 4-level trace tree with redaction.
- [ ] `TODO-OBS-002` — `src/ukmcp/observability/metrics.py`: Implement `MetricsCollector` for stage latencies, tokens, cost, cache hit rate, and error rate.
- [ ] `TODO-OBS-003` — `src/ukmcp/observability/langfuse.py`: Integrate optional non-blocking Langfuse export with redaction and sampled live evaluation.
- [ ] `TODO-EVAL-001` — `evals/promptfooconfig.yaml`: Wire a custom provider calling UK-MCP `SynthesisService` into Promptfoo.
- [ ] `TODO-EVAL-002` — `evals/datasets/sample_cases.yaml`, `prompts/quality_judge.md`: Build golden evaluation datasets and calibrated quality-judge rubrics.
- [ ] `TODO-EVAL-003` — `evals/assertions/xml_and_fidelity.py`: Add deterministic assertions for Markdown balance, code/math/table preservation, citations, and injection resistance.
- [ ] `TODO-EVAL-004` — `.github/workflows/eval.yml`: Enable the evaluation quality gate once real datasets and thresholds exist.

## Phase 9 — Deployment (4 TODOs)

- [ ] `TODO-DEPLOY-001` — `Dockerfile`: Tune optional extras and add a lightweight HTTP healthcheck endpoint for `streamable-http` mode.
- [ ] `TODO-DEPLOY-002` — `.github/workflows/deploy.yml`: Implement Google Cloud Run deployment using Workload Identity Federation.
- [ ] `TODO-DEPLOY-003` — `.github/workflows/ci.yml`: Add dependency vulnerability auditing and secret scanning for production-ready CI.
- [ ] `TODO-DEPLOY-004` — `.github/workflows/ci.yml`, `.github/workflows/deploy.yml`: Integrate Dagger pipeline and verify local `uvx` distribution.

---

**Total: 62 unique TODOs across 10 Phases.**
