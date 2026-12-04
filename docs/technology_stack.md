# Technology Stack & Dependency Strategy (UK-MCP)

## 1. Core and Optional Technologies

| Component | Primary Technology | Alternative / Fallback | Template Status |
|---|---|---|---|
| Language | Python 3.12 | | Core (required) |
| Package Manager | `uv` | | Core (required) |
| Data Validation | Pydantic v2 | | Core (installed) |
| Configuration | `pydantic-settings` + `PyYAML` | | Core (installed) |
| MCP Server | FastMCP (`stdio` / `streamable-http`) | | Core (installed) |
| HTTP Client | HTTPX (`AsyncClient`) | | Core (installed) |
| Concurrency | `asyncio` | | Stdlib |
| Structured Logging | `structlog` | Stdlib `logging` | Core (installed) |
| Search Provider | Tavily | Exa, SearXNG | Optional (`--extra search`) |
| Web Crawler | Crawl4AI | Firecrawl | Optional (`--extra web`) |
| Fast PDF Parser | PyMuPDF4LLM | | Optional (`--extra docs-fast`) |
| Deep Document Parser | Docling | MinerU, Marker | Optional (`--extra docs-deep`) |
| Office/EPUB/IPYNB Parser | MarkItDown | Docling | Optional (`--extra docs-office`) |
| LLM Gateway | LiteLLM | Bifrost | Optional (`--extra llm`) |
| Cache | Redis | In-memory | Optional (`--extra cache`) |
| Tracing & LLMOps | OpenTelemetry / OpenLLMetry, Langfuse | | Optional (`--extra observability`) |
| Testing, Lint & Types | Pytest, `pytest-asyncio`, Ruff, mypy | | Dev (`--extra dev`) |
| LLM Evaluation | Promptfoo | | Manual / CI eval (`evals/`) |
| Packaging & Deploy | Docker, Docker Compose, GitHub Actions | Dagger, Google Cloud Run, `uvx` | Template ready |

## 2. Dependency Hygiene Rules

1. **Lightweight base template:** Only install dependencies required to run schemas, configuration, structured logging, DI, and the FastMCP server (`fastmcp`, `httpx`, `pydantic`, `pydantic-settings`, `pyyaml`, `structlog`).
2. **Optional extras + lazy imports for heavy libraries:** Large dependencies (`docling`, `crawl4ai`, `litellm`, `redis`, `langfuse`) live under `[project.optional-dependencies]` in `pyproject.toml` and should be lazily imported inside methods when invoked.
3. **Zero vendor lock-in:** Every search, crawl, parser, LLM, and cache backend sits behind a `Protocol` and is selectable via configuration.
4. **Verify official docs before integrating:** Never guess third-party SDK signatures or parameters when implementing adapters in later phases.
