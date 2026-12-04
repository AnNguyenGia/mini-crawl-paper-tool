# API & MCP Tool Contract (UK-MCP)

## 1. MCP Server & Transports

- **Server Name:** `universal-knowledge-mcp`
- **Local Transport (`stdio`):** Designed for Codex CLI and local AI agents. `stdout` is strictly reserved for MCP JSON-RPC messages; all logs go to `stderr`.
- **Remote Transport (`streamable-http`):** Default endpoint `/mcp`. Automatically disables local host filesystem reading (`allow_local_file_access == False`) to prevent arbitrary file disclosure.

## 2. Registered MCP Tools

### 2.1. Primary Tool: `collect_knowledge`

```python
async def collect_knowledge(
    query: str,
    local_file_paths: list[str] | None = None,
    urls: list[str] | None = None,
    max_sources: int = 10,
    max_context_tokens: int = 30000,
    enable_web_search: bool = True,
) -> CollectKnowledgeResponse
```

- **Input validation:** `CollectKnowledgeRequest` (`extra="forbid"`, non-blank `query`, `max_sources` in `[1, 50]`, `max_context_tokens` in `[1000, 500000]`).
- **Output:** `CollectKnowledgeResponse`:
  - `request_id`: Correlation ID.
  - `status`: `success` | `partial_success` | `failed` | `not_implemented`.
  - `context`: `KnowledgeContext | None` (including `packaged_xml`).
  - `metrics`: `PipelineMetrics` (per-stage latency, input/output tokens, estimated cost, successful/failed sources, cache hits).
  - `errors`: `list[StageError]`.
  - `warnings`: `list[str]`.

### 2.2. Auxiliary Tools (for Debugging & Step-Level Reuse)

| Tool | Pipeline Stage | Purpose |
|---|---|---|
| `search_sources(query, limit=10)` | STEP 1 | Test source discovery, classification, and ranking independently |
| `extract_url(url)` | STEP 2 | Test single-URL extraction (web page or remote document) |
| `extract_local_file(file_path)` | STEP 2B | Test local document extraction (`stdio` mode only) |

## 3. XML Long Context Contract (`<collected_knowledge>`)

```xml
<collected_knowledge>
    <query>...</query>
    <summary>...</summary>
    <sections>
        <section id="section_1">
            <title>...</title>
            <content>...</content>
            <citation_ref>S1</citation_ref>
        </section>
    </sections>
    <sources>
        <source id="S1">
            <title>...</title>
            <url>...</url>
            <page>...</page>
        </source>
    </sources>
    <warnings>...</warnings>
    <metadata>
        <total_tokens>...</total_tokens>
        <source_count>...</source_count>
        <truncated>false</truncated>
    </metadata>
</collected_knowledge>
```

All element bodies and attributes must be XML-escaped via `xml.etree.ElementTree` (never manual string interpolation) and round-trip parseable.
