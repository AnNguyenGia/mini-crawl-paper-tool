"""Domain exception hierarchy for Universal Knowledge MCP.

Centralizing domain errors keeps stage error handling consistent across
Source Scout, Hybrid Extractors, LLM Gateway, Synthesizer, Cache, and Security
guardrails without coupling modules to third-party exception types.
"""

from __future__ import annotations


class UKMCPError(Exception):
    """Base exception for all Universal Knowledge MCP domain errors."""


class ConfigurationError(UKMCPError):
    """Raised when application or provider configuration is invalid or incomplete."""


class SecurityViolationError(UKMCPError):
    """Raised when a security guardrail rejects an unsafe path, URL, or payload."""


class PathSecurityError(SecurityViolationError):
    """Raised when a local file path violates canonical root or symlink rules."""


class SSRFSecurityError(SecurityViolationError):
    """Raised when a remote URL targets a blocked or private network destination."""


class ResourceLimitError(SecurityViolationError):
    """Raised when a file size, page count, or decompression limit is exceeded."""


class SearchProviderError(UKMCPError):
    """Raised when a web search provider request fails or returns invalid data."""


class ExtractionError(UKMCPError):
    """Raised when web or document content extraction fails."""


class UnsupportedSourceError(ExtractionError):
    """Raised when no extractor is registered for a given source type."""


class LLMGatewayError(UKMCPError):
    """Raised when an LLM provider request fails, times out, or violates schema."""


class SynthesisError(UKMCPError):
    """Raised when deduplication, synthesis, or XML packaging fails."""


class IntegrityValidationError(SynthesisError):
    """Raised when protected blocks or citations fail post-synthesis verification."""


class CacheError(UKMCPError):
    """Raised when an underlying cache backend encounters a fatal error."""
