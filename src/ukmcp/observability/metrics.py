"""Pipeline metrics aggregation skeleton (latency, tokens, cost, cache & extraction rates)."""

from __future__ import annotations

from ukmcp.schemas.response import PipelineMetrics


class MetricsCollector:
    """Collects per-request and aggregate pipeline metrics for `PipelineMetrics` and telemetry."""

    def record_stage_latency(self, stage_name: str, duration_ms: float) -> None:
        """Record elapsed execution latency for a named pipeline stage."""
        # TODO[OBS-002]: Implement stage latency, token, cost, cache, and error rate tracking.
        #
        # Learning objectives:
        # - Measure stage-by-stage p50/p95 latencies (`search`, `extraction`, `synthesis`).
        # - Track extraction success rate, cache hit rate, token consumption, and estimated cost.
        #
        # Implementation steps:
        # 1. Accumulate per-request stage timings into `PipelineMetrics`.
        # 2. Expose optional OpenTelemetry counters/histograms when `OTEL_ENABLED=true`.
        # 3. Compute extraction success rate (`successful / (successful + failed)`)
        #    and cache hit rate.
        #
        # Acceptance criteria:
        # - Produces accurate non-negative `PipelineMetrics` per request.
        # - Never raises exceptions that interrupt pipeline execution.
        _ = (stage_name, duration_ms)
        raise NotImplementedError("TODO-OBS-002")

    def finalize_metrics(self) -> PipelineMetrics:
        """Build a validated `PipelineMetrics` snapshot for `CollectKnowledgeResponse`."""
        # TODO[OBS-002]: Aggregate recorded timings, token usage, cost, and counters.
        raise NotImplementedError("TODO-OBS-002")
