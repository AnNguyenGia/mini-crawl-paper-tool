"""Local filesystem security guardrails against Path Traversal and symlink escapes."""

from __future__ import annotations

from pathlib import Path


class PathValidator:
    """Enforces canonical root containment and transport-level local access policies."""

    def __init__(
        self,
        allowed_roots: list[Path],
        *,
        allow_local_access: bool = True,
    ) -> None:
        self._allowed_roots = [root.expanduser().resolve() for root in allowed_roots]
        self._allow_local_access = allow_local_access

    @property
    def allowed_roots(self) -> tuple[Path, ...]:
        """Immutable tuple of resolved allowed root directories."""
        return tuple(self._allowed_roots)

    @property
    def allow_local_access(self) -> bool:
        """Whether local file access is enabled in the current server mode."""
        return self._allow_local_access

    def validate_path(self, raw_path: str | Path) -> Path:
        """Validate a user-supplied path against allowed roots and symlink escape rules.

        Args:
            raw_path: Relative or absolute path provided by a client.

        Returns:
            Canonical, resolved `Path` strictly contained within an allowed root.

        Raises:
            PathSecurityError: If local access is disabled, path contains traversal/null bytes,
                resolves outside `allowed_roots`, or escapes via a symbolic link.
        """
        # TODO[SECURITY-001]: Implement strict Path Traversal and symlink escape protection.
        #
        # Learning objectives:
        # - Understand why string prefix checks (`str(p).startswith(root)`) are vulnerable
        #   (e.g. `/data/input_secret` matching `/data/input`).
        # - Use `Path.resolve(strict=True)` and `Path.is_relative_to(root)` safely.
        # - Understand why remote MCP HTTP clients MUST NOT read arbitrary host paths.
        #
        # Implementation steps:
        # 1. Immediately raise `PathSecurityError` if `not self._allow_local_access`.
        # 2. Reject empty paths or paths containing NUL bytes (`\x00`).
        # 3. Resolve relative paths safely and canonicalize with `.resolve(strict=True)` so
        #    all `..` segments and symbolic links are dereferenced.
        # 4. Verify `canonical_path.is_relative_to(root)` for at least one root in
        #    `self._allowed_roots`.
        # 5. Verify target is a regular file (`canonical_path.is_file()`).
        # 6. Return `canonical_path`.
        #
        # Acceptance criteria:
        # - Blocks `../`, `..\\`, URL-encoded traversal, absolute paths outside roots,
        #   sibling-prefix directories (`/data/input2`), and symlinks pointing outside roots.
        # - Blocks ALL local file access when `allow_local_access=False` (remote HTTP mode).
        _ = raw_path
        raise NotImplementedError("TODO-SECURITY-001")
