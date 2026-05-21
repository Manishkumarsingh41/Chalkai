from __future__ import annotations

from app.services.orchestration.prompt_registry import (
    BASE_SYSTEM,
    DEPTH_PROMPTS,
    DIAGRAM_PROMPT,
    MODE_PROMPTS,
    RECOVERY_PROMPT,
    SEQUENCING_PROMPT,
)
from app.services.orchestration.types import PromptBundle


class PromptOrchestrator:
    def build(self, mode: str, depth: str) -> PromptBundle:
        return PromptBundle(
            system=BASE_SYSTEM,
            mode=MODE_PROMPTS.get(mode, MODE_PROMPTS["teacher"]),
            depth=DEPTH_PROMPTS.get(depth, DEPTH_PROMPTS["standard"]),
            diagram=DIAGRAM_PROMPT,
            sequencing=SEQUENCING_PROMPT,
            recovery=RECOVERY_PROMPT
        )

    def assemble(self, bundle: PromptBundle, user_question: str) -> str:
        return "\n\n".join(
            [
                bundle.system,
                bundle.mode,
                bundle.depth,
                bundle.diagram,
                bundle.sequencing,
                f"User Question: {user_question}"
            ]
        )

    def recovery_prompt(self, bundle: PromptBundle, error: str) -> str:
        return "\n\n".join(
            [bundle.system, bundle.recovery, f"Error: {error}"]
        )
