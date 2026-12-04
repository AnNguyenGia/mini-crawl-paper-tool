# syntax=docker/dockerfile:1
# =============================================================================
# Universal Knowledge MCP (UK-MCP) - Multi-Stage Production Container Template
# TODO[DEPLOY-001]: Tune optional dependency extras and non-root runtime profile
# once business logic extractors (Crawl4AI, Docling, etc.) are implemented.
# =============================================================================

FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

COPY --from=ghcr.io/astral-sh/uv:0.6.3 /uv /uvx /bin/

WORKDIR /app

# Install core dependencies first for better Docker layer caching.
COPY pyproject.toml README.md ./
COPY src ./src
COPY configs ./configs
COPY prompts ./prompts

RUN uv sync --no-dev --no-install-project && \
    uv sync --no-dev

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" \
    APP_ENV=production \
    MCP_TRANSPORT=streamable-http \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8000

RUN groupadd --gid 10001 ukmcp && \
    useradd --uid 10001 --gid 10001 --shell /usr/sbin/nologin --create-home ukmcp

WORKDIR /app

COPY --from=builder --chown=ukmcp:ukmcp /app/.venv /app/.venv
COPY --from=builder --chown=ukmcp:ukmcp /app/src /app/src
COPY --from=builder --chown=ukmcp:ukmcp /app/configs /app/configs
COPY --from=builder --chown=ukmcp:ukmcp /app/prompts /app/prompts

USER ukmcp

EXPOSE 8000

# TODO[DEPLOY-001]: Add a lightweight HTTP healthcheck endpoint in streamable-http mode.
ENTRYPOINT ["ukmcp"]
