"""In-memory TTL cache skeleton (zero external service dependencies)."""

from __future__ import annotations


class InMemoryCache:
    """Lightweight process-local TTL cache implementing `BaseCache`.

    Useful for single-user local `stdio` runs and as an automatic fallback when
    Redis is disabled or temporarily unavailable.
    """

    def __init__(self, *, max_entries: int = 512) -> None:
        self._max_entries = max_entries
        self._store: dict[str, tuple[float, bytes]] = {}

    async def get(self, key: str) -> bytes | None:
        """Retrieve a non-expired value from memory, evicting expired keys lazily."""
        # TODO[CACHE-002]: Implement in-memory TTL cache with bounded LRU/size eviction.
        #
        # Learning objectives:
        # - Use `time.monotonic()` (not wall-clock `time.time()`) for TTL expiration.
        # - Bound memory usage with `max_entries` eviction so long-running servers do not leak RAM.
        #
        # Implementation steps:
        # 1. Look up `key` in `self._store`.
        # 2. If missing or expired (`monotonic() >= expires_at`), delete and return None.
        # 3. Return cached `bytes` payload.
        _ = key
        raise NotImplementedError("TODO-CACHE-002")

    async def set(self, key: str, value: bytes, ttl: int) -> None:
        """Store `value` in memory with a monotonic TTL deadline."""
        # TODO[CACHE-002]: Store `(monotonic() + ttl, value)` and enforce `max_entries`.
        _ = (key, value, ttl)
        raise NotImplementedError("TODO-CACHE-002")

    async def delete(self, key: str) -> None:
        """Remove `key` from memory if present."""
        # TODO[CACHE-002]: Delete `key` cleanly from `self._store`.
        _ = key
        raise NotImplementedError("TODO-CACHE-002")
