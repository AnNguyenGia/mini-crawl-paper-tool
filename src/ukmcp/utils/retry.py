"""Asynchronous retry with exponential backoff and jitter skeleton."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Configuration controlling retry count, exponential backoff, and jitter."""

    max_attempts: int = 3
    base_delay_seconds: float = 0.5
    max_delay_seconds: float = 10.0
    jitter_ratio: float = 0.25


async def retry_async[TResult](
    operation: Callable[[], Awaitable[TResult]],
    *,
    policy: RetryPolicy | None = None,
    retryable_exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
) -> TResult:
    """Execute an async callable with bounded exponential backoff on retryable errors.

    Args:
        operation: Zero-argument async factory executing the protected call.
        policy: Retry configuration (defaults to `RetryPolicy()`).
        retryable_exceptions: Exception classes eligible for retry.

    Returns:
        Result returned by `operation()`.

    Raises:
        BaseException: Re-raises the last encountered exception once attempts are exhausted,
            or immediately on `asyncio.CancelledError` / non-retryable exceptions.
    """
    # TODO[PERF-001]: Implement exponential backoff with jitter and cancellation awareness.
    #
    # Learning objectives:
    # - Avoid thundering-herd retries by applying randomized jitter.
    # - Never swallow `asyncio.CancelledError` or retry permanent 4xx client errors.
    #
    # Implementation steps:
    # 1. Loop up to `policy.max_attempts`.
    # 2. Catch only `retryable_exceptions`; let `asyncio.CancelledError` propagate immediately.
    # 3. Compute `delay = min(max_delay, base_delay * (2 ** attempt))` with jitter.
    # 4. Sleep via `await asyncio.sleep(delay)` before retrying.
    #
    # Acceptance criteria:
    # - Succeeds when a transient error clears within `max_attempts`.
    # - Fails fast on non-retryable exceptions.
    _ = (operation, policy, retryable_exceptions)
    raise NotImplementedError("TODO-PERF-001")
