"""Application configuration powered by pydantic-settings.

Supports layered loading with clear precedence:
1. Explicit constructor kwargs (highest priority, ideal for tests)
2. Environment variables
3. `.env` file
4. Optional YAML environment profile (`configs/{app_env}.yaml`)
5. Optional YAML defaults (`configs/default.yaml`)
6. Field defaults in `AppSettings` (lowest priority)

Sensitive credentials use `SecretStr` to prevent accidental plaintext logging.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)

TransportMode = Literal["stdio", "streamable-http"]
AppEnvironment = Literal["development", "staging", "production", "test"]
SearchProviderName = Literal["tavily", "exa", "searxng"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


def _resolve_yaml_files() -> list[Path]:
    """Return existing YAML config files ordered from highest to lowest override priority."""
    config_dir = Path(os.environ.get("UKMCP_CONFIG_DIR", "configs"))
    app_env = os.environ.get("APP_ENV", "development").strip().lower()
    candidates = [
        config_dir / f"{app_env}.yaml",
        config_dir / "default.yaml",
    ]
    return [path for path in candidates if path.is_file()]


class AppSettings(BaseSettings):
    """Validated runtime settings for Universal Knowledge MCP.

    All provider choices, model identifiers, and resource limits are driven by
    configuration rather than hardcoded constants.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Core application settings
    app_env: AppEnvironment = Field(default="development")
    log_level: LogLevel = Field(default="INFO")

    # MCP transport configuration
    mcp_transport: TransportMode = Field(default="stdio")
    mcp_host: str = Field(default="127.0.0.1")
    mcp_port: int = Field(default=8000, ge=1, le=65535)
    mcp_auth_token: SecretStr | None = Field(default=None)

    # Search provider settings
    search_provider: SearchProviderName = Field(default="tavily")
    tavily_api_key: SecretStr | None = Field(default=None)
    exa_api_key: SecretStr | None = Field(default=None)
    searxng_base_url: str | None = Field(default=None)

    # LLM gateway settings (never hardcode model IDs or credentials)
    llm_provider: str = Field(default="")
    llm_api_key: SecretStr | None = Field(default=None)
    scout_model: str = Field(default="")
    synthesizer_model: str = Field(default="")

    # Pipeline limits & concurrency controls
    max_sources: int = Field(default=10, ge=1, le=50)
    max_context_tokens: int = Field(default=30_000, ge=1_000, le=500_000)
    max_web_concurrency: int = Field(default=5, ge=1, le=32)
    max_document_concurrency: int = Field(default=2, ge=1, le=16)
    request_timeout_seconds: int = Field(default=120, ge=5, le=600)

    # Local filesystem & parser guardrails
    allowed_local_roots: list[str] = Field(default_factory=lambda: ["./data/input"])
    max_file_size_mb: int = Field(default=50, ge=1, le=500)
    max_pdf_pages: int = Field(default=200, ge=1, le=2000)

    # Optional cache layer
    cache_enabled: bool = Field(default=False)
    redis_url: str = Field(default="redis://localhost:6379/0")
    cache_default_ttl_seconds: int = Field(default=3600, ge=10, le=604_800)

    # Optional observability & evaluation settings
    langfuse_enabled: bool = Field(default=False)
    langfuse_public_key: SecretStr | None = Field(default=None)
    langfuse_secret_key: SecretStr | None = Field(default=None)
    langfuse_host: str | None = Field(default=None)

    otel_enabled: bool = Field(default=False)
    eval_sample_rate: float = Field(default=0.05, ge=0.0, le=1.0)

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalize_log_level(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @field_validator("allowed_local_roots")
    @classmethod
    def _validate_allowed_local_roots(cls, value: list[str]) -> list[str]:
        cleaned = [root.strip() for root in value if root.strip()]
        if not cleaned:
            raise ValueError("allowed_local_roots must contain at least one directory path.")
        return cleaned

    @property
    def allow_local_file_access(self) -> bool:
        """Return whether direct local file reading is permitted in the active transport mode.

        Local file access is enabled in stdio mode. Remote streamable-http mode
        blocks arbitrary host filesystem access by default.
        """
        return self.mcp_transport == "stdio"

    def resolved_allowed_local_roots(self) -> list[Path]:
        """Resolve configured local root directories to canonical absolute paths."""
        return [Path(root).expanduser().resolve() for root in self.allowed_local_roots]

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Customize source priority so env vars override YAML defaults cleanly."""
        yaml_sources = tuple(
            YamlConfigSettingsSource(settings_cls, yaml_file=path) for path in _resolve_yaml_files()
        )
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            *yaml_sources,
            file_secret_settings,
        )


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return a cached `AppSettings` singleton for runtime usage."""
    return AppSettings()
