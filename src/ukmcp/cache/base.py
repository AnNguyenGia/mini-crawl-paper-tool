"""Cache interface protocol and deterministic cache key specification."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class BaseCache(Protocol):
    """Asynchronous byte-oriented cache protocol shared by In-Memory and Redis backends."""

    async def get(self, key: str) -> bytes | None:
        """Retrieve a cached payload by key, returning None on cache miss or expiry."""
        ...

    async def set(self, key: str, value: bytes, ttl: int) -> None:
        """Store `value` under `key` with a time-to-live of `ttl` seconds."""
        ...

    async def delete(self, key: str) -> None:
        """Invalidate a cached entry by key (no-op if key does not exist)."""
        ...


def build_cache_key(
    namespace: str,
    identifier: str,
    *,
    parser_version: str | None = None,
    tenant_scope: str | None = None,
) -> str:
    """Build a collision-resistant, versioned, and tenant-scoped cache key.

    Args:
        namespace: Logical bucket (`search`, `web`, `document`).
        identifier: Canonical URL, query, or file content hash.
        parser_version: Parser identifier/version so parser upgrades auto-invalidate old entries.
        tenant_scope: Optional user/workspace scope preventing private document cross-leakage.

    Returns:
        Deterministic cache key string.
    """
    # TODO[CACHE-001]: Implement deterministic, versioned, tenant-isolated cache key builder.
    #
    # Learning objectives:
    # - Prevent cache poisoning and cross-user leakage of private local/remote documents.
    # - Automatically invalidate stale entries whenever `parser_version` changes.
    #
    # Implementation steps:
    # 1. Hash `identifier` with SHA-256 to keep keys bounded and Redis-safe.
    # 2. Include `namespace`, optional `tenant_scope`, and `parser_version` in the key prefix.
    # 3. Never embed raw private file paths or API keys directly in cache keys.
    #
    # Acceptance criteria:
    # - Changing `parser_version` or `tenant_scope` always produces a distinct key.
    _ = (namespace, identifier, parser_version, tenant_scope)
    raise NotImplementedError("TODO-CACHE-001")
