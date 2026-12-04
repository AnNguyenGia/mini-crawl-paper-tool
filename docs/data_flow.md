# Data Flow Specification — Universal Knowledge MCP (UK-MCP)

This document traces how data transforms across Pydantic v2 contracts from the incoming MCP tool call through to the `<collected_knowledge>` XML response.

## 1. End-to-End Data Flow Diagram

```mermaid
flowchart LR
    Req["CollectKnowledgeRequest"] --> Val["Validation & Guardrails"]
    Val -->|explicit urls/paths| ExpSrc["list[Source] (Explicit)"]
    Val -->|if enable_web_search| Scout["STEP 1: Source Scout"]
    Scout --> WebSrc["list[Source] (Discovered)"]

    ExpSrc --> Merge["Merge & URL Deduplicate"]
    WebSrc --> Merge
    Merge --> SelSrc["Selected list[Source] (<= max_sources)"]

    SelSrc --> Router["STEP 2: ExtractorRouter"]
    Router -->|WEB_HTML| Web["Web Extractor (Crawl4AI/Firecrawl)"]
    Router -->|PDF/Office/Code/Text| Doc["Document Extractors"]
    Web --> Docs["list[ExtractedDocument] (Unified Markdown)"]
    Doc --> Docs

    Docs --> Dedup["Exact + Semantic Deduplication"]
    Dedup --> Protect["ProtectedBlock Extraction (Code/Math/Table)"]
    Protect --> Budget["ContextBudgetManager (<= max_context_tokens)"]
    Budget --> Frame["PromptInjectionGuard (Untrusted Framing)"]
    Frame --> SynthLLM["Synthesizer LLM (Structured JSON, No Tools)"]
    SynthLLM --> Restore["Restore Protected Blocks + Validate Citations & Integrity"]
    Restore --> XML["XMLContextPackager (<collected_knowledge>)"]
    XML --> Resp["CollectKnowledgeResponse (+ PipelineMetrics, errors, warnings)"]
```

## 2. Stage-by-Stage Transformations

1. **Request Intake (`CollectKnowledgeRequest`):**
   - Strips whitespace, assigns a unique `request_id`, and validates `max_sources` and `max_context_tokens`.
   - Rejects `local_file_paths` immediately at the MCP boundary whenever `MCP_TRANSPORT != "stdio"`.
2. **STEP 1 — Source Scout (`list[Source]`):**
   - Emits normalized `Source` objects carrying `source_id`, `url`/`local_path`, `source_type` (`SourceType`), `mime_type`, `relevance_score`, and `credibility_score`.
   - Completely skipped when `enable_web_search=False` for local-only or direct-URL workflows.
3. **STEP 2 — Hybrid Extraction (`list[ExtractedDocument]`):**
   - Normalizes HTML, PDF, Office, Notebook, CSV, plain text, and source code into a single unified format: **Markdown** paired with `content_hash` (SHA-256), `parser_name`, `page_count`, `token_count`, `extraction_time_ms`, and `warnings`.
   - Standalone image sources are excluded; residual HTML `<img>` elements are stripped.
   - Individual extraction failures emit `StageError` entries without aborting sibling tasks (`PARTIAL_SUCCESS`).
4. **STEP 3 — Synthesis & Packaging (`KnowledgeContext` -> XML):**
   - Deduplicates exact copies via `content_hash` and near-duplicates locally without a Vector Database.
   - Replaces code blocks, math formulas, and critical tables with immutable `ProtectedBlock` placeholders before calling the LLM.
   - Wraps source text in explicit `<untrusted_source>` envelopes separated from system instructions.
   - Validates LLM structured JSON via Pydantic v2, restores verbatim protected blocks, checks citation grounding, and runs `validate_integrity()`.
   - Serializes `<collected_knowledge>` via `xml.etree.ElementTree` (automatic XML 1.0 escaping) into `KnowledgeContext.packaged_xml`.
5. **Response Envelope (`CollectKnowledgeResponse`):**
   - Returns `request_id`, `status`, `context`, `metrics` (`PipelineMetrics`), `errors`, and `warnings`.
