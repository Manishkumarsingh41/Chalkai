from __future__ import annotations

from app.services.gemini.types import BoardPatch, SemanticResponse


class PatchAdapter:
    def to_patches(self, response: SemanticResponse) -> list[BoardPatch]:
        if response.board_patches:
            return sorted(response.board_patches, key=lambda patch: patch.id)
        patches: list[BoardPatch] = []
        for step in response.steps:
            patches.append(
                BoardPatch(
                    id=f"step:{step.id}",
                    op="add",
                    target="teaching_step",
                    payload={
                        "title": step.title,
                        "explanation": step.explanation,
                        "teaching_goal": step.teaching_goal
                    }
                )
            )
        for intent in response.diagram_intents:
            patches.append(
                BoardPatch(
                    id=f"diagram:{intent.id}",
                    op="add",
                    target="diagram_intent",
                    payload={
                        "kind": intent.kind,
                        "description": intent.description,
                        "constraints": intent.constraints
                    }
                )
            )
        return patches
