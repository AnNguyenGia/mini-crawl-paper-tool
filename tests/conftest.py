"""Shared Pytest fixtures for offline unit, security, integration, and E2E tests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from ukmcp.config import AppSettings
from ukmcp.dependencies import AppContainer, build_container


@pytest.fixture()
def allowed_root(tmp_path: Path) -> Path:
    """Create an isolated temporary directory acting as `ALLOWED_LOCAL_ROOTS`."""
    root = tmp_path / "allowed_input"
    root.mkdir(parents=True, exist_ok=True)
    return root


@pytest.fixture()
def test_settings(allowed_root: Path) -> AppSettings:
    """Return offline `AppSettings` requiring zero Redis, paid APIs, or live keys."""
    return AppSettings(
        app_env="test",
        log_level="INFO",
        mcp_transport="stdio",
        allowed_local_roots=[str(allowed_root)],
        cache_enabled=False,
        langfuse_enabled=False,
        otel_enabled=False,
    )


@pytest.fixture()
async def app_container(test_settings: AppSettings) -> AsyncIterator[AppContainer]:
    """Provide a wired `AppContainer` and clean up async resources after each test."""
    container = build_container(test_settings)
    try:
        yield container
    finally:
        await container.aclose()
