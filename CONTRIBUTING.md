# Contributing & Engineering Standards

This document defines the workflow and quality standards for implementing modules or contributing to **Universal Knowledge MCP (UK-MCP)**.

## 1. Core Principles

1. **Implement one TODO at a time in dependency order** following `ROADMAP.md` and `TODO.md`.
2. **Never fabricate fake runtime data** to make unimplemented features look working.
3. **Never delete, comment out, or weaken tests** to force CI to pass.
4. **Never hardcode API keys, secrets, or model IDs** in source code; route all configuration through `AppSettings`.
5. **Respect project scope:** Do not add standalone image crawling, image search, or independent image analysis.

## 2. Language & Code Style Conventions

- **English everywhere:** Use clear, idiomatic English for all source code, identifiers, docstrings, comments, prompts, tests, and documentation.
- **Strict typing:** Target Python 3.12+ and maintain full compliance with `mypy --strict`.
- **MCP `stdio` hygiene:** Never write to `stdout` using `print()`; emit all logs through `structlog` to `stderr`.

## 3. Standard Workflow per TODO

1. Read the corresponding chapter in `docs/learning_roadmap.md` and the `# TODO[ID]` block in the target module.
2. Check the official documentation of any third-party library before writing integration code.
3. Implement clean, focused logic conforming to existing `Protocol` and Pydantic v2 contracts.
4. Remove `@pytest.mark.xfail` or `@pytest.mark.skip` from the matching tests and add edge-case coverage (never call paid APIs in unit tests).
5. Run the full verification suite before committing:

```bash
uv run ruff check src tests scripts evals
uv run ruff format --check src tests scripts evals
uv run mypy src/ukmcp
uv run pytest
uv run python scripts/smoke_test.py
```

6. Mark the completed item `[x]` in `TODO.md` and update documentation if behavior or contracts changed.

## 4. Pre-commit Hooks

Install `pre-commit` hooks to enforce formatting, linting, YAML/JSON validity, and private-key detection on every commit:

```bash
uv run pre-commit install
```
