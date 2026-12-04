# AGENTS.md — Mandatory Rules for Codex CLI & AI Coding Agents

This file establishes mandatory behavioral rules for **Codex CLI** and any **AI Coding Agent** operating inside the **Universal Knowledge MCP (UK-MCP)** repository.

## 1. Repository Context

This repository is a **self-guided engineering template** designed for incremental learning and hands-on implementation following `ROADMAP.md`, `TODO.md`, and `docs/learning_roadmap.md`.

## 2. Hard Rules

1. **DO NOT auto-complete the entire TODO backlog.**
   - Never implement unrequested modules or multiple TODOs proactively.
   - Only implement a specific `TODO-...` item or module when explicitly requested by the user.
2. **DO NOT alter the architecture arbitrarily.**
   - Preserve the **Linear Pipeline**, **Modular Monolith**, and **Dependency Inversion (`Protocol`)** boundaries.
   - Do not introduce LangGraph, Multi-Agent frameworks, Vector Databases, RAG, Microservices, Kubernetes, or a frontend UI.
   - Do not add standalone image crawling, image search, or image analysis capabilities.
3. **DO NOT hardcode API keys, credentials, or model IDs.**
   - All credentials and provider/model selections must flow through `ukmcp.config.AppSettings` (`SecretStr`).
   - Never leak secrets into logs, traces, exception messages, or LLM prompts.
4. **DO NOT bypass Security Guardrails.**
   - Never weaken or bypass `PathValidator`, `URLValidator`, `ResourceLimits`, or the rule blocking local file access in `streamable-http` mode.
   - Never treat regex-based prompt-injection detection as a standalone security boundary; preserve System Instruction vs. Untrusted Data separation and keep tool-calling disabled during synthesis.
5. **DO NOT delete, skip, or weaken tests to make CI pass.**
   - Never return fake/stub runtime data pretending an unimplemented feature works.
   - Never send requests to paid external APIs in unit tests or default CI.
6. **Explain clearly when asked.**
   - When the user asks how something works or requests guidance, prioritize engineering trade-offs, mental models, and algorithm design before writing code for them.
7. **Update documentation and `TODO.md` honestly.**
   - Only mark a TODO `[x]` in `TODO.md` after `ruff`, `mypy`, and `pytest` genuinely pass.

## 3. Technical Conventions

- Target Python 3.12+ with complete type annotations passing `mypy --strict`.
- Use clear English for all source code, docstrings, comments, tests, and documentation.
- Verify official library documentation (FastMCP, Crawl4AI, Docling, LiteLLM, PyMuPDF4LLM, MarkItDown, etc.) before integrating external APIs.
- For `stdio` MCP transport, never call `print()` to `stdout`; route all logging through `structlog` to `stderr`.
