"""Unit tests verifying AppSettings, secret redaction, logging, and DI container boilerplate."""

from __future__ import annotations

from pathlib import Path

import pytest

from ukmcp.config import AppSettings
from ukmcp.dependencies import build_container
from ukmcp.observability.logging import _redact_sensitive_fields


@pytest.mark.unit
def test_settings_transport_controls_local_file_access(allowed_root: Path) -> None:
    stdio_settings = AppSettings(
        mcp_transport="stdio",
        allowed_local_roots=[str(allowed_root)],
    )
    assert stdio_settings.allow_local_file_access is True

    http_settings = AppSettings(
        mcp_transport="streamable-http",
        allowed_local_roots=[str(allowed_root)],
    )
    assert http_settings.allow_local_file_access is False


@pytest.mark.unit
def test_settings_mask_secrets_in_repr() -> None:
    settings = AppSettings(
        tavily_api_key="tvly-super-secret-value",  # type: ignore[arg-type]
        llm_api_key="sk-super-secret-llm-key",  # type: ignore[arg-type]
    )
    rendered = repr(settings)
    assert "tvly-super-secret-value" not in rendered
    assert "sk-super-secret-llm-key" not in rendered


@pytest.mark.unit
def test_log_processor_redacts_sensitive_keys() -> None:
    event = {
        "event": "provider.request",
        "api_key": "secret-123",
        "authorization_header": "Bearer xyz",
        "query": "safe text",
    }
    redacted = _redact_sensitive_fields(None, "info", event)
    assert redacted["api_key"] == "***REDACTED***"
    assert redacted["authorization_header"] == "***REDACTED***"
    assert redacted["query"] == "safe text"


@pytest.mark.unit
async def test_di_container_builds_offline_without_redis_or_api_keys(
    test_settings: AppSettings,
) -> None:
    container = build_container(test_settings)
    try:
        assert container.cache is None
        assert container.search_provider.provider_name == "tavily"
        assert container.orchestrator is not None
    finally:
        await container.aclose()
