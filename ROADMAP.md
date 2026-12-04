# Implementation Roadmap — Universal Knowledge MCP (UK-MCP)

This roadmap organizes the project into 10 dependency-ordered phases. Each phase links directly to unique TODO IDs in `TODO.md` and detailed study guidance in `docs/learning_roadmap.md`.

## Phase Dependency Graph

```text
Phase 0 (Foundation)
   └── Phase 1 (MCP Fundamentals)
          ├── Phase 2 (Source Scout)
          ├── Phase 3 (Content Extraction)  <── benefits from Phase 6 Path/URL validators early
          └── Phase 4 (LLM Integration)
                 └── Phase 5 (Knowledge Synthesis)
                        └── Phase 6 (Pipeline Integration & Security)
                               └── Phase 7 (Caching & Performance)
                                      └── Phase 8 (LLMOps & Evaluation)
                                             └── Phase 9 (Deployment)
```

---

## Phase 0 — Foundation
- **Status:** Core boilerplate completed; remaining task is `TODO-FOUNDATION-001` (text normalization & SHA-256 hashing).
- **Scope:** Python 3.12, `uv`, Pydantic v2 schemas, `pydantic-settings`, `structlog`, Ruff, strict mypy, Pytest, and baseline GitHub Actions CI.
- **Exit Criteria:** `ruff`, `mypy`, `pytest`, and `scripts/smoke_test.py` pass cleanly; `compute_content_hash` passes unit tests.

## Phase 1 — MCP Fundamentals
- **TODOs:** `TODO-MCP-001` .. `TODO-MCP-003`.
- **Scope:** MCP architecture, FastMCP, tool registration (`collect_knowledge`, `search_sources`, `extract_url`, `extract_local_file`), `stdio` transport, cancellation/error mapping, remote HTTP authentication, and Codex CLI integration.
- **Exit Criteria:** Codex CLI connects to `ukmcp` over `stdio`, discovers all 4 tool schemas, and receives structured responses.

## Phase 2 — Source Scout (STEP 1)
- **TODOs:** `TODO-SCOUT-001` .. `TODO-SCOUT-008`.
- **Scope:** Async HTTPX, Tavily / Exa / SearXNG adapters behind `BaseSearchProvider`, query normalization, URL deduplication, MIME + extension classification, and hybrid relevance/credibility ranking.
- **Exit Criteria:** `SourceScoutService.search` returns at most `limit` deduplicated, classified, and ranked sources and can be bypassed completely for local-only or direct-URL requests.

## Phase 3 — Content Extraction (STEP 2)
- **TODOs:** `TODO-WEB-001` .. `003`, `TODO-DOC-001` .. `008`, `TODO-EXTRACT-001` .. `002`.
- **Scope:** Streaming downloader & magic-byte verification, Crawl4AI / Firecrawl web extractors (excluding standalone images), PyMuPDF4LLM fast-path, Docling deep parser, MarkItDown for Office/IPYNB/EPUB, `SourceCodeExtractor`, `LocalDocumentReader`, and bounded concurrent `ExtractorRouter` with partial success.
- **Exit Criteria:** All supported formats normalize to `ExtractedDocument` Markdown with transparent warnings when complex tables or equations degrade.

## Phase 4 — LLM Integration
- **TODOs:** `TODO-LLM-001` .. `TODO-LLM-005`.
- **Scope:** LiteLLM gateway, separate `SCOUT_MODEL` and `SYNTHESIZER_MODEL` config, structured output parsing + Pydantic v2 validation, token counting, cost tracking, and prompt versioning.
- **Exit Criteria:** Providers and models switch purely via configuration; all unit tests run 100% offline with mocks.

## Phase 5 — Knowledge Synthesis (STEP 3)
- **TODOs:** `TODO-SYNTHESIS-001` .. `TODO-SYNTHESIS-008`.
- **Scope:** Exact hash deduplication, local semantic/near-duplicate deduplication (without a Vector DB), Protected Block extraction/restoration (code, math, tables), token budget allocation, citation grounding validation, integrity verification (`validate_integrity`), and escaped `<collected_knowledge>` XML packaging.
- **Exit Criteria:** XML always parses cleanly, zero unresolved placeholders leak, code/math/tables remain verbatim, and every citation resolves to a real source.

## Phase 6 — Pipeline Integration & Security
- **TODOs:** `TODO-PIPELINE-001` .. `002`, `TODO-SECURITY-001` .. `006`.
- **Scope:** 13-step linear `PipelineOrchestrator`, Path Traversal & symlink escape protection, SSRF / redirect / DNS rebinding protection, indirect prompt injection framing & advisory scanning, file/page/zip-bomb resource limits, and all 8 E2E scenarios.
- **Exit Criteria:** All `tests/security/` and `tests/e2e/` tests pass genuinely with `xfail`/`skip` markers removed.

## Phase 7 — Caching & Performance
- **TODOs:** `TODO-CACHE-001` .. `003`, `TODO-PERF-001` .. `002`.
- **Scope:** Versioned & tenant-scoped cache keys, In-memory TTL cache, optional async Redis cache with automatic fallback, exponential backoff with jitter, async token-bucket rate limiting, and latency benchmarking.
- **Exit Criteria:** Cache hits reduce latency; disabling or stopping Redis never breaks the core pipeline.

## Phase 8 — LLMOps & Evaluation
- **TODOs:** `TODO-OBS-001` .. `003`, `TODO-EVAL-001` .. `004`.
- **Scope:** 4-level OpenTelemetry span tree, `MetricsCollector`, optional Langfuse integration with redaction and sampled live evaluation, Promptfoo golden datasets, and deterministic assertions.
- **Exit Criteria:** Stage latency, token usage, cost, and all 10 Promptfoo quality dimensions are measurable; observability outages never disrupt user requests.

## Phase 9 — Deployment & Distribution
- **TODOs:** `TODO-DEPLOY-001` .. `004`.
- **Scope:** Production Dockerfile extras & healthcheck, authenticated `streamable-http`, CI dependency audit & secret scanning, Dagger pipeline, Google Cloud Run template, and local `uvx` distribution.
- **Exit Criteria:** Server runs cleanly both locally (`uvx`/stdio) and in a non-root container (`streamable-http`) after all quality and security gates pass.
