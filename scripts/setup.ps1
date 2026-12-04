# Setup script for Windows PowerShell local development using uv.
$ErrorActionPreference = "Stop"

Write-Host "[ukmcp] Checking uv installation..."
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Error "ERROR: 'uv' is not installed. Install it from https://docs.astral.sh/uv/"
    exit 1
}

Write-Host "[ukmcp] Syncing Python 3.12 environment with dev dependencies..."
uv sync --extra dev
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[ukmcp] Created .env from .env.example (never commit .env)."
}

Write-Host "[ukmcp] Running lint, type check, pytest, and smoke test..."
uv run ruff check src tests scripts
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

uv run mypy src/ukmcp
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

uv run pytest
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

uv run python scripts/smoke_test.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[ukmcp] Setup complete."
