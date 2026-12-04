# Packaging & Deployment Guide (UK-MCP)

> **Guardrail Notice:** During the Project Template stage, production deployment (`.github/workflows/deploy.yml`) is **intentionally blocked** so an incomplete or unauthenticated server cannot be deployed accidentally.

## 1. Local Distribution (Codex CLI & `uvx`)

### Run directly from local source (`stdio`)
```bash
uv run ukmcp --transport stdio
```

### Distribute locally via `uvx` (Phase 9 — `TODO-DEPLOY-004`)
Once the package is complete and built:
```bash
uvx --from . ukmcp --transport stdio
```

See `examples/mcp_config.toml` for the Codex CLI MCP client registration snippet.

## 2. Local Container Execution (Docker & Docker Compose)

```bash
# Build runtime image
docker build --target runtime -t ukmcp:local .

# Start Streamable HTTP server without Redis
docker compose up --build ukmcp

# Start server with optional Redis cache profile
docker compose --profile cache up --build
```

## 3. Google Cloud Run Deployment Checklist (Phase 9 — `TODO-DEPLOY-002`)

Before enabling `.github/workflows/deploy.yml`:
1. Implement remote HTTP authentication (`TODO-MCP-003`: Bearer Token or OAuth).
2. Tune optional dependency extras and add a lightweight healthcheck endpoint in `Dockerfile` (`TODO-DEPLOY-001`).
3. Configure GCP Workload Identity Federation (never store static service-account JSON keys in GitHub Secrets).
4. Inject runtime secrets (`TAVILY_API_KEY`, `LLM_API_KEY`, `MCP_AUTH_TOKEN`, `REDIS_URL`) via Secret Manager.
5. Run with `MCP_TRANSPORT=streamable-http`, `MCP_HOST=0.0.0.0`, `MCP_PORT=8000` (keeping `allow_local_file_access=False`).

## 4. Dagger Integration (Phase 9 — `TODO-DEPLOY-004`)

Phase 9 reserves integration hooks for **Dagger** so lint, typecheck, test, container build, and deploy pipelines can execute identically on local developer machines and CI runners without vendor-specific YAML lock-in.
