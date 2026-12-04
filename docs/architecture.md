# System Architecture — Universal Knowledge MCP (UK-MCP)

## 1. Architectural Principles

UK-MCP is built around two core architectural decisions:
1. **Linear Pipeline (3 explicit stages):** `Source Scout -> Hybrid Extractor -> Synthesizer & XML Packager`.
2. **Modular Monolith + Dependency Inversion:** Everything lives in a single Python package (`ukmcp`) with strict module boundaries where every external provider sits behind a `Protocol` (`BaseSearchProvider`, `BaseExtractor`, `BaseLLMClient`, `BaseCache`).

### Why a Linear Pipeline (Instead of Multi-Agent / LangGraph in v1)
- **Predictable latency and cost:** LLM invocations are strictly bounded (at most one optional Scout ranking call plus one Synthesizer call), eliminating runaway autonomous agent loops.
- **High testability and debuggability:** Every stage has an explicit Pydantic v2 data contract (`CollectKnowledgeRequest -> list[Source] -> list[ExtractedDocument] -> KnowledgeContext -> CollectKnowledgeResponse`).
- **Clear security boundaries:** Untrusted web and document content flows one-way into a synthesis layer with **zero tool execution privileges**.

### Why a Modular Monolith (Instead of Microservices / Kubernetes in v1)
- **Dual distribution simplicity:** Runs cleanly as a single local `stdio` process (`uvx` / Codex CLI) and packages cleanly into a single container for Google Cloud Run (`streamable-http`).
- **Zero distributed-systems tax:** No message brokers, service meshes, or cross-service RPC overhead between pipeline stages.
- **Future extraction path:** Because dependencies are composed at one Composition Root (`src/ukmcp/dependencies.py`) against `Protocol` interfaces, heavy workers (e.g., deep PDF parsing) can later be split out without rewriting domain logic.

## 2. Component Diagram

```mermaid
flowchart TD
    Client["Codex CLI / AI Agent (MCP Client)"]
    Server["FastMCP Server (server.py)"]
    Sec["Security Guardrails (path, url, limits, injection)"]
    Orch["PipelineOrchestrator (pipeline/orchestrator.py)"]

    Scout["STEP 1: SourceScoutService"]
    SearchProv["BaseSearchProvider (Tavily / Exa / SearXNG)"]
    Cls["SourceClassifier"]
    Rank["SourceRanker"]

    Router["STEP 2: ExtractorRouter"]
    WebExt["Web Extractors (Crawl4AI / Firecrawl)"]
    DocExt["Document Extractors (PyMuPDF4LLM / Docling / MarkItDown / SourceCode / LocalReader)"]
    Down["DocumentDownloader"]

    Synth["STEP 3: SynthesisService"]
    Dedup["ContentDeduplicator"]
    Budget["ContextBudgetManager"]
    Guard["IntegrityGuard & CitationValidator"]
    Pack["XMLContextPackager"]

    LLM["BaseLLMClient (LiteLLMGateway)"]
    Cache["BaseCache (InMemory / Redis - Optional)"]
    Obs["Observability (structlog, OTEL, Langfuse)"]

    Client -->|MCP stdio / Streamable HTTP| Server
    Server --> Sec
    Server --> Orch
    Orch --> Scout
    Orch --> Router
    Orch --> Synth

    Scout --> SearchProv
    Scout --> Cls
    Scout --> Rank
    Rank -.->|Optional| LLM

    Router --> WebExt
    Router --> DocExt
    DocExt --> Down
    WebExt --> Sec
    DocExt --> Sec
    Down --> Sec

    Synth --> Dedup
    Synth --> Budget
    Synth --> Guard
    Synth --> LLM
    Synth --> Pack

    Scout -.-> Cache
    Router -.-> Cache
    Orch -.-> Obs
```

## 3. Sequence Diagram (`collect_knowledge` Flow)

```mermaid
sequenceDiagram
    actor Agent as Codex CLI / AI Agent
    participant MCP as FastMCP Server
    participant Orch as PipelineOrchestrator
    participant Sec as Security Guardrails
    participant Scout as SourceScoutService
    participant Ext as ExtractorRouter
    participant Synth as SynthesisService
    participant LLM as LiteLLMGateway

    Agent->>MCP: collect_knowledge(query, urls, local_file_paths, ...)
    MCP->>MCP: Validate CollectKnowledgeRequest & transport local policy
    MCP->>Orch: run(request)
    Orch->>Sec: Validate explicit local_file_paths & urls

    alt enable_web_search == True
        Orch->>Scout: search(query, limit)
        Scout-->>Orch: Ranked list[Source]
    else Local/URL only
        Note over Orch,Scout: Skip Source Scout completely
    end

    Orch->>Ext: extract_many(merged_sources)
    par Bounded Web Concurrency
        Ext->>Sec: URLValidator (SSRF & redirect)
        Ext-->>Ext: Crawl4AI -> Markdown
    and Bounded Document Concurrency
        Ext->>Sec: PathValidator & ResourceLimits
        Ext-->>Ext: Docling/PyMuPDF/MarkItDown/Code -> Markdown
    end
    Ext-->>Orch: list[ExtractedDocument] + partial errors

    Orch->>Synth: synthesize(query, documents, max_context_tokens)
    Synth->>Synth: Deduplicate -> Extract Protected Blocks -> Fit Budget
    Synth->>Sec: Frame untrusted data (PromptInjectionGuard)
    Synth->>LLM: generate_structured(no tools)
    LLM-->>Synth: Structured synthesis + LLMUsage
    Synth->>Synth: Restore Protected Blocks -> Validate Citations & Integrity -> Package XML
    Synth-->>Orch: KnowledgeContext (with packaged_xml)

    Orch-->>MCP: CollectKnowledgeResponse (context, metrics, warnings, errors)
    MCP-->>Agent: Structured MCP tool response
```

## 4. Module Dependency Matrix

| Module | Allowed Dependencies | Forbidden Direct Dependencies |
|---|---|---|
| `schemas/` | `pydantic`, stdlib only | All domain/runtime modules |
| `exceptions.py` | stdlib only | All other modules |
| `config.py` | `pydantic-settings`, `pyyaml` | Providers, Server, Pipeline |
| `security/` | `exceptions`, stdlib | Search/Web/LLM providers |
| `scout/` | `schemas`, `exceptions`, `cache/base`, `llm/base` | `extractors/`, `synthesis/`, `server.py` |
| `extractors/` | `schemas`, `exceptions`, `security/` | `scout/`, `synthesis/`, `server.py` |
| `synthesis/` | `schemas`, `exceptions`, `llm/base`, `security/` | `scout/`, `extractors/`, `server.py` |
| `pipeline/` | STEP 1/2/3 services, `security/`, `observability/` | `server.py` (MCP transport layer) |
| `dependencies.py` | Composition Root — wires concrete adapters | Must not contain business logic |
| `server.py` | `fastmcp`, `config`, `dependencies`, `schemas` | Provider/parser internals |

### Layout Adjustment Note
- Added `src/ukmcp/exceptions.py`: Centralizes typed domain exceptions (`SearchProviderError`, `ExtractionError`, `PathSecurityError`, `SSRFSecurityError`, `ResourceLimitError`, `LLMGatewayError`, `SynthesisError`, `IntegrityValidationError`, `CacheError`) so docstrings, `Raises:` contracts, and `StageError` mapping stay consistent without cross-module coupling.
