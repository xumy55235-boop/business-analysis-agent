"""Versioned YAML prompt loader with SHA-256 content fingerprinting."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class PromptSpec:
    """Immutable specification of a versioned agent role prompt."""

    version: str
    role: str
    display_name: str
    recommended_model: str
    system_instruction: str
    sha256: str
    source_path: Path


class PromptRegistry:
    """Loads and validates all role prompts from the versioned prompts/ directory."""

    REQUIRED_ROLES = (
        "orchestrator",
        "code_analyst",
        "market_researcher",
        "critic_auditor",
        "report_synthesizer",
    )

    def __init__(self, prompts_dir: Path | None = None) -> None:
        if prompts_dir is None:
            prompts_dir = Path(__file__).resolve().parents[3] / "prompts"
        self.prompts_dir = prompts_dir

    def load_role(self, role: str) -> PromptSpec:
        path = self.prompts_dir / f"{role}.yaml"
        embedded_map: dict[str, str] | None = globals().get("EMBEDDED_PROMPTS_YAML")
        if path.exists():
            raw_text = path.read_text(encoding="utf-8")
        elif embedded_map and role in embedded_map:
            raw_text = embedded_map[role]
            path = Path(f"<embedded:{role}.yaml>")
        else:
            raise FileNotFoundError(f"Prompt YAML not found for role '{role}': {path}")
        data = yaml.safe_load(raw_text)
        for key in ("version", "role", "display_name", "recommended_model", "system_instruction"):
            if not data.get(key):
                raise ValueError(f"Missing required field '{key}' in {path}")
        digest = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]
        return PromptSpec(
            version=str(data["version"]),
            role=str(data["role"]),
            display_name=str(data["display_name"]),
            recommended_model=str(data["recommended_model"]),
            system_instruction=str(data["system_instruction"]).strip(),
            sha256=digest,
            source_path=path,
        )

    def load_all(self) -> dict[str, PromptSpec]:
        return {role: self.load_role(role) for role in self.REQUIRED_ROLES}
