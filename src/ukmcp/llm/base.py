"""Provider-agnostic LLM client protocol and usage telemetry dataclasses."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, TypeVar, runtime_checkable

from pydantic import BaseModel

TModel = TypeVar("TModel", bound=BaseModel)


@dataclass(frozen=True, slots=True)
class LLMMessage:
    """Single chat message passed to an LLM provider."""

    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True, slots=True)
class LLMUsage:
    """Token consumption and cost estimate returned by an LLM invocation."""

    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0
    model: str = ""


@dataclass(frozen=True, slots=True)
class LLMResponse:
    """Raw text completion envelope with usage metadata."""

    content: str
    usage: LLMUsage = field(default_factory=LLMUsage)
    prompt_version: str | None = None


@runtime_checkable
class BaseLLMClient(Protocol):
    """Provider-independent asynchronous interface for Scout and Synthesizer LLMs.

    Implementations MUST disable tool/function calling during knowledge synthesis
    and MUST NEVER inject API keys or server credentials into prompt messages.
    """

    async def complete(
        self,
        messages: list[LLMMessage],
        *,
        model: str | None = None,
        temperature: float = 0.0,
        max_tokens: int | None = None,
        timeout_seconds: float | None = None,
    ) -> LLMResponse:
        """Generate a raw text completion from the configured LLM gateway."""
        ...

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        response_model: type[TModel],
        *,
        model: str | None = None,
        temperature: float = 0.0,
        max_tokens: int | None = None,
    ) -> tuple[TModel, LLMUsage]:
        """Generate and validate a Pydantic-structured output from the LLM gateway."""
        ...

    def count_tokens(self, text: str, *, model: str | None = None) -> int:
        """Estimate token count for a string relative to the target model."""
        ...
