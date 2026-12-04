# Use Case Specification — Universal Knowledge MCP (UK-MCP)

This document defines the 8 core use cases guiding pipeline design, E2E test scenarios, and quality evaluation.

---

## UC01: Collect Knowledge from the Internet
- **Actor:** Codex CLI / AI Agent acting on behalf of a user.
- **Precondition:** MCP Server is running; search provider (Tavily/Exa/SearXNG), Web Extractor, and Synthesizer LLM are configured.
- **Main Flow:**
  1. Actor calls `collect_knowledge(query=..., enable_web_search=True)`.
  2. Server validates `CollectKnowledgeRequest`.
  3. STEP 1 (Source Scout) normalizes the query, searches, deduplicates URLs, classifies formats, and ranks candidates.
  4. STEP 2 (Web Extractor) crawls selected URLs concurrently (excluding images, ads, and navigation chrome) into Markdown.
  5. STEP 3 (Synthesizer) deduplicates content, preserves code/math/tables, synthesizes sections, and packages `<collected_knowledge>` XML with citations.
  6. Server returns `CollectKnowledgeResponse(status=SUCCESS)`.
- **Alternative Flow:** If zero valid sources are discovered or extracted, server returns `status=FAILED` with clear diagnostics and never fabricates content.
- **Postcondition:** Actor receives structured Long Context with verified URL citations and execution metrics.

## UC02: Read Local PDF Documents
- **Actor:** Codex CLI running locally over `stdio` transport.
- **Precondition:** PDF resides strictly inside `ALLOWED_LOCAL_ROOTS`; size <= `MAX_FILE_SIZE_MB`; page count <= `MAX_PDF_PAGES`.
- **Main Flow:**
  1. Actor calls `collect_knowledge(query=..., local_file_paths=[...], enable_web_search=False)`.
  2. `PathValidator` verifies canonical path containment and blocks symlink escapes; `ResourceLimits` enforces file size and page bounds.
  3. Pipeline bypasses STEP 1 (Source Scout) completely.
  4. STEP 2 uses `PyMuPDF4LLM` fast-path for native-text PDFs or `Docling` for scientific PDFs with complex tables/formulas, preserving page numbers.
  5. STEP 3 synthesizes and returns XML including `<page>` citation metadata.
- **Alternative Flow:** Paths outside `ALLOWED_LOCAL_ROOTS` or calls made over `streamable-http` are rejected immediately with `PathSecurityError`.
- **Postcondition:** PDF content is returned with page-level citations and explicit warnings if tables or equations degraded during parsing.

## UC03: Read Multiple Document Formats
- **Actor:** Codex CLI / AI Agent.
- **Precondition:** Multiple heterogeneous files (PDF, DOCX, PPTX, XLSX, CSV, MD, TXT, IPYNB, EPUB, JSON/YAML/TOML) exist inside allowed paths or valid URLs.
- **Main Flow:**
  1. `SourceClassifier` combines MIME inspection and extension heuristics to classify each file.
  2. `ExtractorRouter` dispatches each source to its matching extractor (`Docling`, `PyMuPDF4LLM`, `MarkItDown`, `SourceCodeExtractor`, `LocalDocumentReader`) while checking OOXML/EPUB archives for zip bombs.
  3. All outputs normalize into `ExtractedDocument` Markdown.
  4. STEP 3 merges and synthesizes knowledge across all formats into one `KnowledgeContext`.
- **Alternative Flow:** Unsupported formats (executables, standalone images) are skipped and recorded in `errors`/`warnings`.
- **Postcondition:** Actor receives one unified context spanning multiple document types.

## UC04: Combine Web and Local Documents
- **Actor:** Codex CLI / AI Agent.
- **Precondition:** Request supplies `query` along with `local_file_paths` and/or explicit `urls`, with `enable_web_search=True`.
- **Main Flow:**
  1. Pipeline collects explicit local/URL sources and Source Scout discoveries.
  2. Merges and deduplicates sources while enforcing `max_sources`.
  3. Runs Branch 2A (Web) and Branch 2B (Documents) concurrently under separate concurrency semaphores.
  4. STEP 3 synthesizes both internal and external knowledge, explicitly highlighting contradictions between sources.
- **Alternative Flow:** If total tokens exceed `max_context_tokens`, `ContextBudgetManager` trims lower-priority content safely, sets `truncated=true`, and emits a warning.
- **Postcondition:** Synthesized context integrates both local and web sources with clear URL vs. local path citations.

## UC05: Extract Source Code
- **Actor:** Codex CLI / AI Agent.
- **Precondition:** Valid source code files exist inside `ALLOWED_LOCAL_ROOTS` or at valid raw-code URLs.
- **Main Flow:**
  1. `SourceCodeExtractor` reads code purely as static text (never executing it), wraps it in language-tagged fenced blocks, and captures `line_range`.
  2. `IntegrityGuard` extracts code blocks into `ProtectedBlock` placeholders before invoking the Synthesizer LLM.
  3. Post-synthesis, blocks are restored verbatim and verified via `validate_integrity()`.
- **Alternative Flow:** Binary files containing null bytes are rejected cleanly with `ExtractionError`.
- **Postcondition:** Source code is preserved byte-for-byte without LLM edits.

## UC06: Return Context with Grounded Citations
- **Actor:** Codex CLI / AI Agent.
- **Precondition:** At least one `ExtractedDocument` succeeded.
- **Main Flow:**
  1. `CitationValidator` assigns deterministic short IDs (`S1`, `S2`, ...) bound to upstream `source_id`s.
  2. Synthesizer generates `<section>` elements referencing `<citation_ref>` tags.
  3. `CitationValidator.validate()` verifies every `citation_ref` resolves to a real source.
  4. `XMLContextPackager` emits well-formed `<sections>` and `<sources>` XML.
- **Alternative Flow:** Hallucinated citation references trigger warnings or `IntegrityValidationError`.
- **Postcondition:** Downstream AI agents can trace every claim back to its exact URL, PDF page, or source code line range.

## UC07: Handle Partial Source Failures Gracefully
- **Actor:** Codex CLI / AI Agent.
- **Precondition:** Request targets multiple sources where one or more encounter timeouts, HTTP 404/403, SSRF blocks, or corrupted files.
- **Main Flow:**
  1. `ExtractorRouter.extract_many()` isolates per-source exceptions (`return_exceptions=True`).
  2. Failed sources are recorded in `errors: list[StageError]` and increment `metrics.failed_sources`.
  3. Successful sources proceed to STEP 3 synthesis.
  4. Server returns `status=PARTIAL_SUCCESS` along with `context`, `errors`, and `warnings`.
- **Alternative Flow:** If 100% of sources fail, server returns `status=FAILED` with `context=None`.
- **Postcondition:** A single broken URL or unreadable document never crashes the whole pipeline.

## UC08: Monitor Pipeline Quality & Operations
- **Actor:** LLMOps / Platform Engineer.
- **Precondition:** Structured logging is active; optional OpenTelemetry, Langfuse, and Promptfoo suites are configured.
- **Main Flow:**
  1. Each request carries `request_id` and `trace_id` across the 4-level span tree.
  2. System records stage latencies, input/output tokens, estimated cost, cache hit rate, and extraction success rate.
  3. Sensitive fields are redacted prior to log output or trace export.
  4. Engineers run Promptfoo evaluations against golden datasets across all 10 quality criteria.
- **Alternative Flow:** If Langfuse or an OTLP collector is unreachable, errors are logged internally and never fail the primary knowledge request.
- **Postcondition:** Engineers have quantitative visibility into quality, latency, and cost regressions.
