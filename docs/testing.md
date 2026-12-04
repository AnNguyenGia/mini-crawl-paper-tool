# Testing & Quality Evaluation Strategy (UK-MCP)

## 1. Test Pyramid & Tiers

| Tier | Directory | Scope | Calls Paid APIs? |
|---|---|---|---|
| Unit Tests | `tests/unit/` | Schemas, config, DI, MCP server, URL normalization, classification, routing, hashing, citations, token budget, XML | **No** |
| Security Tests | `tests/security/` | Path traversal, symlink escape, SSRF, redirect SSRF, prompt injection framing, resource limits | **No** |
| Integration Tests | `tests/integration/` | Search providers, Crawl4AI, document parsers, LLM gateway, Redis, MCP transports | **No in default CI** (mocks / local services) |
| End-to-End Tests | `tests/e2e/` | 8 complete pipeline scenarios (web, local PDF, multi-format, hybrid, partial failure, zero sources, over budget, injection) | Mocked or opt-in only |
| Promptfoo Evals | `evals/` | 10 synthesis quality & security dimensions on golden datasets | **Manual trigger only** (`workflow_dispatch`) |

## 2. Honesty-First Testing Policy

- **Completed boilerplate -> Real passing tests:** `test_schemas.py`, `test_config_and_di.py`, and `test_mcp_server.py` verify real runtime behavior of the template.
- **Unimplemented business logic -> Strict `xfail(raises=NotImplementedError, strict=True)` or documented `skip`:**
  - Never write dummy assertions that artificially pass.
  - Because `strict=True` is set, the moment you implement a function, Pytest flags an `XPASS` failure reminding you to remove `@pytest.mark.xfail` and promote the test into a genuine passing test.

## 3. Scaffolding CI vs. Production-Ready CI

### Scaffolding CI (Current — `.github/workflows/ci.yml`)
- Runs automatically on push/PR: `ruff check`, `ruff format --check`, `mypy`, `pytest -m "not integration and not e2e"`, `scripts/smoke_test.py`, static security lint (`ruff --select S`), and `docker build` (no push).
- Requires zero paid API keys, zero cloud resources, and no running Redis instance.

### Production-Ready CI/CD (Unlocked after Phases 1–8)
- Enable integration & E2E suites (using HTTP/LLM mocks and a Redis service container).
- Add dependency vulnerability scanning (`pip-audit` / `uv audit`) and secret scanning (`TODO-DEPLOY-003`).
- Enable the Promptfoo evaluation gate (`.github/workflows/eval.yml`, `TODO-EVAL-004`) backed by calibrated datasets and quantitative pass thresholds.
- Unlock `.github/workflows/deploy.yml` (`TODO-DEPLOY-002`) only after all quality and security gates pass.

## 4. Common Test Commands

```bash
# Run offline unit & security tests (matches default CI)
uv run pytest -m "not integration and not e2e"

# Run full test suite (displays explicit skip/xfail summary)
uv run pytest

# Run security tests only
uv run pytest -m security
```
