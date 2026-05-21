from __future__ import annotations

from typing import Any, TypedDict

from app.services.gemini.patch_adapter import PatchAdapter
from app.services.gemini.types import SemanticResponse
from app.services.gemini.validator import ResponseValidator
from app.services.orchestration.prompt_orchestrator import PromptOrchestrator
from app.services.orchestration.types import LessonRequest
from app.services.planner.teaching_planner import TeachingPlanner
from app.services.planner.types import PlanningOutput


class ValidationOutput(TypedDict):
    semantic: SemanticResponse
    patches: list[dict[str, Any]]


class GenerationPipeline:
    def __init__(self) -> None:
        self._planner = TeachingPlanner()
        self._prompt_orchestrator = PromptOrchestrator()
        self._validator = ResponseValidator()
        self._patch_adapter = PatchAdapter()

    def plan(self, request: LessonRequest) -> PlanningOutput:
        return self._planner.execute(
            user_question=request.user_question,
            topic=request.topic,
            mode=request.mode,
            depth=request.depth,
            prior_knowledge=request.prior_knowledge
        )

    def build_prompt(self, request: LessonRequest) -> str:
        bundle = self._prompt_orchestrator.build(request.mode, request.depth)
        return self._prompt_orchestrator.assemble(bundle, request.user_question)

    def validate_and_patch(self, response: dict[str, object]) -> ValidationOutput:
        semantic = self._validator.validate_response(response)
        patches = self._patch_adapter.to_patches(semantic)
        return {
            "semantic": semantic,
            "patches": [patch.model_dump() for patch in patches]
        }
