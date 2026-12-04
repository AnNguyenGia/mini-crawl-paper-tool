"""Optional Langfuse LLM observability and sampled live evaluation skeleton."""

from __future__ import annotations

from typing import Any


class LangfuseObserver:
    """Optional Langfuse adapter for LLM generations, prompt versions, and sampled evals.

    MUST remain strictly optional and non-blocking: any network or auth failure
    talking to Langfuse MUST be logged and swallowed rather than breaking a user query.
    """

    def __init__(
        self,
        *,
        enabled: bool = False,
        public_key: str | None = None,
        secret_key: str | None = None,
        host: str | None = None,
        eval_sample_rate: float = 0.05,
    ) -> None:
        self._enabled = enabled
        self._public_key = public_key
        self._secret_key = secret_key
        self._host = host
        self._eval_sample_rate = eval_sample_rate

    @property
    def enabled(self) -> bool:
        """Return whether Langfuse reporting is active."""
        return self._enabled

    def record_generation(
        self,
        *,
        trace_id: str,
        name: str,
        model: str,
        prompt_version: str | None,
        input_tokens: int,
        output_tokens: int,
        estimated_cost: float,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Export a redacted LLM generation event to Langfuse when enabled."""
        if not self._enabled:
            return
        # TODO[OBS-003]: Implement Langfuse trace/generation export with redaction & sampling.
        #
        # Learning objectives:
        # - Link prompt template versions to real production quality and cost metrics.
        # - Redact secrets and sensitive document excerpts before sending traces to external SaaS.
        # - Trigger sampled live evaluations (`eval_sample_rate`) asynchronously.
        #
        # Implementation steps:
        # 1. Lazy-import `langfuse.Langfuse` client.
        # 2. Redact credentials and private local content according to privacy policy.
        # 3. Record generation span with model, prompt_version, token usage, and cost.
        # 4. Sample `eval_sample_rate` fraction of traces for quality-judge scoring.
        # 5. Wrap all exporter I/O in exception guards so Langfuse downtime never fails UK-MCP.
        #
        # Acceptance criteria:
        # - No-op when `LANGFUSE_ENABLED=false`.
        # - Never exposes API keys or crashes the pipeline on export error.
        _ = (
            trace_id,
            name,
            model,
            prompt_version,
            input_tokens,
            output_tokens,
            estimated_cost,
            metadata,
        )
        raise NotImplementedError("TODO-OBS-003")

    def flush(self) -> None:
        """Flush buffered Langfuse telemetry cleanly on server shutdown."""
        if not self._enabled:
            return
        # TODO[OBS-003]: Call `client.flush()` inside a safe try/except block.
        return None
