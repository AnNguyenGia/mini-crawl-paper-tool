"""Structured logging configuration using structlog.

IMPORTANT for MCP stdio transport:
All logs are directed strictly to `sys.stderr` so `sys.stdout` remains reserved
exclusively for MCP JSON-RPC protocol frames.
"""

from __future__ import annotations

import logging
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog

_SENSITIVE_KEY_FRAGMENTS: tuple[str, ...] = (
    "api_key",
    "secret",
    "token",
    "password",
    "authorization",
    "credential",
)


def _redact_sensitive_fields(
    _logger: Any,
    _method_name: str,
    event_dict: MutableMapping[str, Any],
) -> MutableMapping[str, Any]:
    """Redact fields whose key names indicate credentials or secrets."""
    for key in list(event_dict.keys()):
        lowered = key.lower()
        if any(fragment in lowered for fragment in _SENSITIVE_KEY_FRAGMENTS):
            event_dict[key] = "***REDACTED***"
    return event_dict


def configure_logging(log_level: str = "INFO", *, json_output: bool = False) -> None:
    """Configure stdlib logging and structlog processors safely for MCP servers.

    Args:
        log_level: Logging threshold (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        json_output: Emit newline-delimited JSON logs when True (production).
    """
    level = getattr(logging, log_level.upper(), logging.INFO)

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stderr,
        level=level,
        force=True,
    )

    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        _redact_sensitive_fields,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    renderer: structlog.types.Processor = (
        structlog.processors.JSONRenderer()
        if json_output
        else structlog.dev.ConsoleRenderer(colors=False)
    )

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a bound structlog logger for the given module name."""
    return structlog.stdlib.get_logger(name)


def bind_correlation_id(request_id: str, trace_id: str | None = None) -> None:
    """Bind request correlation identifiers to the current async context."""
    structlog.contextvars.clear_contextvars()
    context: dict[str, str] = {"request_id": request_id}
    if trace_id:
        context["trace_id"] = trace_id
    structlog.contextvars.bind_contextvars(**context)
