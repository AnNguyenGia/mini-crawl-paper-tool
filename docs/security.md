# Security Architecture & Guardrails (UK-MCP)

This document summarizes the threat model and defense-in-depth controls implemented across `src/ukmcp/security/` and the MCP server boundary.

## 1. Threat Model & Controls

| Threat | Owning Module | Required Defense |
|---|---|---|
| Path Traversal (`../`, sibling prefix bypass, symlink escape) | `security/path_validator.py` | Canonicalize via `Path.resolve(strict=True)` + `Path.is_relative_to(root)`, reject NUL bytes, require regular files. |
| Arbitrary server file reads by remote MCP clients | `config.py`, `server.py`, `path_validator.py` | Automatically set `allow_local_file_access=False` when `MCP_TRANSPORT=streamable-http`. |
| SSRF (loopback, RFC1918, link-local, cloud metadata `169.254.169.254`) | `security/url_validator.py` | Allow only `http`/`https`, resolve DNS up front, verify every IP with `ipaddress`, block cloud metadata hostnames. |
| Redirect SSRF & DNS Rebinding | `security/url_validator.py`, `extractors/downloader.py` | Keep `follow_redirects=False` by default, re-validate every redirect hop, enforce max hops, verify connected peer IP. |
| Resource Exhaustion & ZIP Bombs (DOCX/PPTX/XLSX/EPUB) | `security/limits.py`, `extractors/downloader.py` | Stream downloads with strict byte cap, enforce `MAX_PDF_PAGES`, sum ZIP header uncompressed sizes before extraction. |
| Embedded macros / code execution in documents | `extractors/documents/*` | Static text/layout extraction only; never execute Office macros, notebook cells, or imported source code. |
| Indirect Prompt Injection from websites/PDFs | `security/injection_guard.py`, `llm/gateway.py`, `synthesis/service.py` | **Defense in depth:** separate System Instructions from `<untrusted_source>` data, **disable tool calling completely** during synthesis, validate Pydantic schemas, plus advisory pattern scanning. |
| Secret / PII leakage | `config.py`, `observability/logging.py`, `observability/langfuse.py` | Use `SecretStr`, structlog key redaction processor, trace redaction before export, never inject credentials into LLM prompts. |
| Cross-user private cache leakage | `cache/base.py` | Include `tenant_scope` and `parser_version` in cache keys; never share private document caches across tenants. |
| Unauthenticated remote MCP access | `server.py`, `__main__.py` | Require authentication (`MCP_AUTH_TOKEN` / OAuth) before exposing `streamable-http` publicly (`TODO-MCP-003`). |

## 2. Important Principle on Prompt Injection

Never treat `PromptInjectionGuard.scan_suspicious_patterns()` as a complete security boundary. Attackers can always paraphrase instructions to evade pattern matching. True protection comes from **architectural privilege separation**:
1. The Synthesizer LLM has **zero tools** it can invoke.
2. The Synthesizer LLM receives **zero secrets or credentials** in its prompt context.
3. Protected Blocks and Citations are **deterministically re-verified in code** after LLM generation.
