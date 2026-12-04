#!/usr/bin/env bash
# Setup script for Linux/macOS local development using uv.
set -euo pipefail

echo "[ukmcp] Checking uv installation..."
if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: 'uv' is not installed. Install it from https://docs.astral.sh/uv/"
  exit 1
fi

echo "[ukmcp] Creating virtual environment and installing core + dev dependencies..."
uv sync --extra dev

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "[ukmcp] Created .env from .env.example (edit it only when integrating live providers)."
fi

echo "[ukmcp] Running verification checks..."
uv run ruff check src tests scripts
uv run mypy src/ukmcp
uv run pytest
uv run python scripts/smoke_test.py

echo "[ukmcp] Setup complete."
