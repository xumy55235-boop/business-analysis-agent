"""Central configuration for the Gemini-powered Business Analysis Agent."""

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEPRECATED_GEMINI_PREFIXES = ("gemini-1.5", "gemini-2.0", "gemini-2.5")


class AgentSettings(BaseSettings):
    """Validated runtime settings with Gemini 4 defaults and D-drive workspace paths."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")

    # Gemini 4 Model Routing
    gemini_planner_model: str = Field(default="gemini-4-carbon", alias="GEMINI_PLANNER_MODEL")
    gemini_coder_model: str = Field(default="gemini-4-argon", alias="GEMINI_CODER_MODEL")
    gemini_fast_model: str = Field(default="gemini-4-hydrogen", alias="GEMINI_FAST_MODEL")
    gemini_decision_model: str = Field(default="gemini-decision-1", alias="GEMINI_DECISION_MODEL")
    gemini_vision_model: str = Field(default="gemini-4-carbon", alias="GEMINI_VISION_MODEL")
    gemini_transcribe_model: str = Field(default="gemini-transcribe-1", alias="GEMINI_TRANSCRIBE_MODEL")
    gemini_tts_model: str = Field(default="gemini-3.8-flash-tts", alias="GEMINI_TTS_MODEL")

    # D-Drive Sandbox & Execution Guardrails
    sandbox_work_dir: Path = Field(
        default=Path("D:/dev/ba_agent_workspace"),
        alias="BA_SANDBOX_WORK_DIR",
    )
    max_code_retries: int = Field(default=3, ge=1, le=10)
    code_timeout_seconds: int = Field(default=60, ge=5, le=600)

    @field_validator(
        "gemini_planner_model",
        "gemini_coder_model",
        "gemini_fast_model",
    )
    @classmethod
    def reject_deprecated_gemini_models(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized.startswith(DEPRECATED_GEMINI_PREFIXES):
            raise ValueError(
                f"Deprecated Gemini model '{value}' is not permitted. "
                "Use current Gemini 4 models (e.g., gemini-4-carbon, gemini-4-argon, gemini-4-hydrogen)."
            )
        return value.strip()
