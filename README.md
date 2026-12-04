# Universal Knowledge MCP (UK-MCP)

**Universal Knowledge MCP (UK-MCP)** is a production-oriented **Project Template** built for self-guided learning and step-by-step engineering of an **AI Knowledge Collection System** exposed over the **Model Context Protocol (MCP)**.

> **Current Status:** Architectural Scaffolding / Project Template. The package layout, Pydantic v2 data contracts, layered configuration, structured logging, dependency injection container, FastMCP server, test harness, and CI/CD templates are complete and verified. All **business logic** intentionally raises `NotImplementedError` with structured `TODO` guidance so you can implement each module yourself.

## 1. Problem Statement

When working with **Codex CLI** or other coding and research AI agents, authoritative knowledge is scattered across web documentation, scientific PDFs, Office files (DOCX/PPTX/XLSX), Jupyter Notebooks, and local source code repositories. UK-MCP solves this by providing a predictable, secure knowledge pipeline that:

1. Receives knowledge collection requests from an MCP Client (Codex CLI or AI Agent).
2. Discovers, classifies, and ranks relevant internet sources (when web search is enabled).
3. Extracts text, tables, mathematical formulas, and source code from web pages and documents into unified Markdown.
4. Deduplicates content, preserves code/math/table blocks verbatim, enforces token budgets, and synthesizes a **Structured XML Long Context** with verifiable citations.
5. Enforces Security Guardrails against Path Traversal, SSRF, Resource Exhaustion, and Indirect Prompt Injection.

### Explicitly Out of Scope

- No standalone image crawling, image search, image storage, or image analysis.
- No Image Embeddings or Vision-Language Models (VLMs) in the synthesis pipeline.
- No Vector Database / RAG, Dataset Engineering, model training/fine-tuning, or complex Multi-Agent orchestration in v1.
- No frontend web UI in the initial phases.

*(Document parsers such as Docling may still invoke internal OCR or layout models strictly to recover text, tables, and formulas from PDFs.)*

## 2. High-Level Architecture

```text
Codex CLI / AI Agent
        |
        v
MCP Server (FastMCP: stdio / Streamable HTTP)
        |
        v
Input Validation & Security Guardrails
        |
        v
STEP 1: Source Scout (Search -> Dedup -> Classify -> Rank)
        |
        v
STEP 2: Hybrid Content & Document Extractor
        |
        +-------------------+
        |                   |
        v                   v
   Web Extractor      Document Extractor
        |                   |
        +---------+---------+
                  |
                  v
          Unified Markdown (ExtractedDocument)
                  |
                  v
STEP 3: Synthesizer & Long Context Packager
                  |
                  v
       Structured XML Context (<collected_knowledge>)
                  |
                  v
          Codex CLI / Agent
```

See `docs/architecture.md` for component and sequence diagrams and `docs/data_flow.md` for stage-by-stage schema transformations.

## 3. Technology Stack

| Component | Primary Technology | Alternative / Optional |
|---|---|---|
| Language & Package Manager | Python 3.12, `uv` | |
| Data Validation & Config | Pydantic v2, `pydantic-settings` | YAML profiles (`configs/`) |
| MCP Server & Transport | FastMCP (`stdio`, `streamable-http`) | |
| HTTP & Concurrency | HTTPX, `asyncio` | |
| Search Provider (STEP 1) | Tavily | Exa, SearXNG |
| Web Crawler (STEP 2A) | Crawl4AI | Firecrawl |
| Document Parser (STEP 2B) | Docling, PyMuPDF4LLM, MarkItDown | MinerU / Marker |
| LLM Gateway (STEP 1 & 3) | LiteLLM | Bifrost |
| Cache | Redis (optional) | In-memory |
| Observability & Eval | `structlog`, OpenTelemetry, Langfuse, Promptfoo | |
| Quality & CI/CD | Pytest, Ruff, mypy, GitHub Actions, Docker | Dagger, Cloud Run, `uvx` |

See `docs/technology_stack.md` for optional extras and dependency policy.

## 4. Implemented vs. Unimplemented Components

### Working Out of the Box (Template Boilerplate)
- Modular Monolith package layout (`src/ukmcp`) using Dependency Inversion (`Protocol`).
- Complete Pydantic v2 schemas and enums (`src/ukmcp/schemas/`).
- Layered `AppSettings` (`src/ukmcp/config.py`) combining env vars, `.env`, and YAML profiles with `SecretStr` protection.
- Structured logging via `structlog` written strictly to `stderr` (keeping MCP `stdio` JSON-RPC clean) with automatic sensitive-field redaction.
- Dependency Injection container (`src/ukmcp/dependencies.py`) with clean async shutdown (`aclose`).
- FastMCP server (`src/ukmcp/server.py`, `src/ukmcp/__main__.py`) exposing 4 tool schemas (`collect_knowledge`, `search_sources`, `extract_url`, `extract_local_file`), blocking `local_file_paths` in `streamable-http` mode, and explicitly reporting `not_implemented` (never fake data).
- Passing automated tests for completed boilerplate plus strict `xfail`/`skip` skeletons for unimplemented modules.
- Ruff, strict mypy, pre-commit, Dockerfile, Docker Compose, and GitHub Actions workflow templates.

### Unimplemented Business Logic (Self-Guided via `TODO.md` & `docs/learning_roadmap.md`)
- STEP 1: Tavily / Exa / SearXNG adapters, query normalization, URL deduplication, source classification, and ranking.
- STEP 2: Streaming document downloader, magic-byte inspection, Crawl4AI / Firecrawl extractors, PyMuPDF4LLM / Docling / MarkItDown / SourceCode / LocalReader extractors, and `ExtractorRouter`.
- STEP 3: Exact & semantic deduplication, token budget management, protected block extraction/restoration, citation validation, integrity checks, XML packaging, and `SynthesisService`.
- Security Guardrails: Path Traversal / symlink validation, SSRF & redirect protection, indirect prompt injection framing/scanning, and resource/zip-bomb limits.
- LLM Gateway, Cache Layer (In-memory & Redis), Retry / Rate Limiter, Pipeline Orchestrator, OpenTelemetry / Langfuse, Promptfoo live evaluation, and Cloud Run / Dagger deployment.

## 5. Installation

Prerequisites: Python 3.12 and [`uv`](https://docs.astral.sh/uv/). No Redis, paid API keys, or cloud resources are required to run the base template.

```bash
# Install core + development dependencies
uv sync --extra dev

# Optional: create local .env file (never commit .env)
cp .env.example .env
```

Or run the bootstrap scripts:
- Windows PowerShell: `.\scripts\setup.ps1`
- Linux / macOS: `bash scripts/setup.sh`

Install optional provider extras as you progress through phases:
```bash
uv sync --extra dev --extra search --extra web
uv sync --extra dev --extra docs-fast --extra docs-office
uv sync --extra dev --extra llm --extra cache --extra observability
```

## 6. Running Locally

### `stdio` Transport (default for Codex CLI)
```bash
uv run ukmcp --transport stdio
```

### `streamable-http` Transport (for remote / Docker deployments)
```bash
uv run ukmcp --transport streamable-http --host 127.0.0.1 --port 8000
```

### Docker Compose
```bash
# Run MCP server only (no Redis required)
docker compose up --build ukmcp

# Run with optional Redis cache profile
docker compose --profile cache up --build
```

## 7. Connecting to Codex CLI

Copy the sample snippet from `examples/mcp_config.toml` into `~/.codex/config.toml` and update the repository path:

```toml
[mcp_servers.universal_knowledge]
command = "uv"
args = ["--directory", "/ABSOLUTE/PATH/TO/universal-knowledge-mcp", "run", "ukmcp", "--transport", "stdio"]
```

In template mode, invoking `collect_knowledge` returns `status: "not_implemented"` referencing `TODO-PIPELINE-001`.

## 8. Quality Checks & Testing

```bash
# Lint and format checks
uv run ruff check src tests scripts evals
uv run ruff format --check src tests scripts evals

# Strict static type checking
uv run mypy src/ukmcp

# Run Pytest test suite
uv run pytest

# Run offline smoke test (imports, DI, MCP tool schema registration)
uv run python scripts/smoke_test.py
```

## 9. Learning & Implementation Guides

- `ROADMAP.md` — Dependency-ordered 10-phase implementation plan (Phase 0 -> Phase 9).
- `TODO.md` — Complete registry of all 62 unique TODO IDs mapped 1-to-1 to source code.
- `docs/learning_roadmap.md` — Self-study engineering handbook covering every phase.
- `AGENTS.md` — Mandatory rules for Codex CLI and AI coding agents working in this repository.
