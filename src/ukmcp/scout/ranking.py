"""Source relevance and credibility ranking for STEP 1 (Source Scout)."""

from __future__ import annotations

from ukmcp.llm.base import BaseLLMClient
from ukmcp.schemas.source import Source


class SourceRanker:
    """Scores and ranks candidate sources for relevance and domain credibility."""

    def __init__(self, llm_client: BaseLLMClient | None = None) -> None:
        self._llm_client = llm_client

    async def rank(self, query: str, sources: list[Source]) -> list[Source]:
        """Rank candidate sources by combined relevance and credibility.

        Args:
            query: User knowledge query.
            sources: Deduplicated, classified candidate sources.

        Returns:
            Sources ordered from highest to lowest priority with populated scores.
        """
        return await rank_sources(query=query, sources=sources, llm_client=self._llm_client)


async def rank_sources(
    query: str,
    sources: list[Source],
    *,
    llm_client: BaseLLMClient | None = None,
) -> list[Source]:
    """Evaluate and sort candidate sources for a given query.

    Args:
        query: User query used to judge topical relevance.
        sources: Candidate sources discovered by search providers or user input.
        llm_client: Optional lightweight Scout LLM client for semantic reranking.

    Returns:
        New list of `Source` models sorted by descending composite score.
    """
    # TODO[SCOUT-005]: Implement hybrid heuristic + optional lightweight LLM source ranking.
    #
    # Learning objectives:
    # - Combine deterministic signals (domain credibility, recency, provider score)
    #   with optional LLM-based relevance scoring.
    # - Keep ranking resilient when no LLM is configured (heuristic fallback).
    #
    # Implementation steps:
    # 1. Handle empty `sources` list immediately.
    # 2. Compute baseline `credibility_score` (e.g. official docs, peer-reviewed venues,
    #    code repositories vs low-signal SEO/spam domains).
    # 3. Compute `relevance_score` from search metadata or optional Scout LLM prompt
    #    (`prompts/source_ranking.md`) with structured output validation.
    # 4. Combine relevance and credibility into a deterministic composite ranking key.
    # 5. Return a new list sorted descending with scores clamped to [0.0, 1.0].
    #
    # Acceptance criteria:
    # - Deterministic ordering when scores tie.
    # - Every returned source has `relevance_score` and `credibility_score` in [0.0, 1.0].
    # - Works offline in unit tests without calling a live LLM.
    _ = (query, sources, llm_client)
    raise NotImplementedError("TODO-SCOUT-005")
