"""Network & SSRF security guardrails for untrusted remote URLs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ValidatedURL:
    """Validated remote URL paired with its resolved public IP addresses."""

    url: str
    hostname: str
    port: int
    resolved_ips: tuple[str, ...]


class URLValidator:
    """Prevents SSRF against loopback, private RFC1918, link-local, and cloud metadata endpoints."""

    ALLOWED_SCHEMES: frozenset[str] = frozenset({"http", "https"})

    def __init__(self, *, allow_private_networks: bool = False) -> None:
        self._allow_private_networks = allow_private_networks

    async def validate_url(self, url: str) -> ValidatedURL:
        """Validate URL syntax, scheme, DNS resolution, and target IP safety.

        Args:
            url: Untrusted HTTP/HTTPS URL from user input or search results.

        Returns:
            `ValidatedURL` containing the canonical URL and verified public IP addresses.

        Raises:
            SSRFSecurityError: If scheme is disallowed or any resolved IP is non-public.
        """
        # TODO[SECURITY-002]: Implement SSRF protection for schemes, IPs, and metadata endpoints.
        #
        # Learning objectives:
        # - Understand SSRF attack vectors: `file://`, `gopher://`, `127.0.0.1`, `::1`,
        #   `169.254.169.254` (cloud metadata), RFC1918 ranges, IPv4-mapped IPv6 addresses,
        #   and alternative IP notations (decimal/octal/hex IPs).
        #
        # Implementation steps:
        # 1. Parse URL with `urllib.parse.urlsplit`; enforce `scheme in ALLOWED_SCHEMES`.
        # 2. Reject embedded credentials (`user:pass@host`) and missing hostnames.
        # 3. Resolve hostname asynchronously (`loop.getaddrinfo`) to ALL A/AAAA IP addresses.
        # 4. Inspect every resolved IP with Python's `ipaddress.ip_address(...)`:
        #    reject `is_private`, `is_loopback`, `is_link_local`, `is_multicast`,
        #    `is_reserved`, `is_unspecified`, and IPv6-mapped private IPv4 addresses.
        # 5. Explicitly block known cloud metadata hostnames (`metadata.google.internal`, etc.).
        # 6. Return `ValidatedURL`.
        #
        # Acceptance criteria:
        # - Blocks `file://`, `localhost`, `127.0.0.1`, `[::1]`, `10.0.0.1`, `192.168.1.1`,
        #   and `169.254.169.254`.
        # - Allows public HTTP/HTTPS hosts.
        _ = url
        raise NotImplementedError("TODO-SECURITY-002")

    async def validate_redirect(
        self,
        original_url: str,
        redirect_url: str,
        *,
        hop_count: int,
        max_hops: int = 5,
    ) -> ValidatedURL:
        """Re-validate redirect targets and mitigate DNS rebinding across hops.

        Args:
            original_url: URL that emitted the HTTP 3xx redirect.
            redirect_url: Raw `Location` header target (may be relative).
            hop_count: Current 1-based redirect hop count.
            max_hops: Maximum permitted redirect chain length.

        Returns:
            `ValidatedURL` for the resolved redirect target.

        Raises:
            SSRFSecurityError: If hop limit is exceeded or the target resolves to a blocked IP.
        """
        # TODO[SECURITY-003]: Implement redirect re-validation and DNS rebinding mitigation.
        #
        # Learning objectives:
        # - Understand open-redirect SSRF bypasses and TOCTOU DNS rebinding attacks.
        #
        # Implementation steps:
        # 1. Enforce `hop_count <= max_hops`.
        # 2. Resolve relative `redirect_url` against `original_url` via `urllib.parse.urljoin`.
        # 3. Re-run `await self.validate_url(resolved_target)`.
        # 4. Document/pin resolved IP at connection time (or verify peer IP on connect) to
        #    prevent DNS rebinding between validation and HTTP socket creation.
        #
        # Acceptance criteria:
        # - Rejects public URL redirecting to `http://169.254.169.254/latest/meta-data/`.
        # - Rejects redirect loops exceeding `max_hops`.
        _ = (original_url, redirect_url, hop_count, max_hops)
        raise NotImplementedError("TODO-SECURITY-003")
