"""Official Google Gemini Interactions API client wrapper (google-genai >= 3.5.0)."""

from dataclasses import dataclass
from typing import Any

from google import genai

from ba_agent.config import AgentSettings


@dataclass(frozen=True)
class GeminiTurnResult:
    """Normalized response from a Gemini Interactions API call."""

    interaction_id: str
    model: str
    output_text: str
    total_tokens: int | None = None


class GeminiInteractionsClient:
    """Wrapper around google-genai Interactions API adhering to Gemini 4 best practices.

    Note:
        Per Gemini 4 API specifications, custom sampling parameters (`temperature`,
        `top_p`, `top_k`) are omitted because Gemini 4 manages reasoning sampling natively.
    """

    def __init__(self, settings: AgentSettings | None = None) -> None:
        self.settings = settings or AgentSettings()
        client_kwargs: dict[str, Any] = {}
        if self.settings.gemini_api_key:
            client_kwargs["api_key"] = self.settings.gemini_api_key
        self._client = genai.Client(**client_kwargs)

    def interact(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        model: str | None = None,
        previous_interaction_id: str | None = None,
        max_output_tokens: int | None = None,
        tools: list[Any] | None = None,
    ) -> GeminiTurnResult:
        target_model = model or self.settings.gemini_coder_model
        kwargs: dict[str, Any] = {
            "model": target_model,
            "input": prompt,
        }
        if system_instruction:
            kwargs["system_instruction"] = system_instruction
        if previous_interaction_id:
            kwargs["previous_interaction_id"] = previous_interaction_id
        if max_output_tokens is not None:
            kwargs["generation_config"] = {"max_output_tokens": max_output_tokens}
        if tools:
            kwargs["tools"] = tools

        interaction = self._client.interactions.create(**kwargs)
        total_tokens = getattr(getattr(interaction, "usage", None), "total_tokens", None)
        return GeminiTurnResult(
            interaction_id=str(interaction.id),
            model=target_model,
            output_text=interaction.output_text or "",
            total_tokens=total_tokens,
        )
