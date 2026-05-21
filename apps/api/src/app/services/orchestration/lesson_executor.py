from __future__ import annotations

import logging
import re

from app.services.gemini.streaming import GeminiService
from app.services.orchestration.execution_state import ExecutionState
from app.services.orchestration.fallbacks import FallbackPlanner
from app.services.orchestration.generation_pipeline import GenerationPipeline
from app.services.orchestration.retry_router import RetryRouter
from app.services.orchestration.types import ExecutionResult, LessonRequest
from app.services.planner.types import PlanningOutput

logger = logging.getLogger("chalkai.orchestration")

_KEY_PATTERN = re.compile(r"(key=)[^&\s]+", re.IGNORECASE)


def _sanitize_error(message: str) -> str:
    return _KEY_PATTERN.sub(r"\1REDACTED", message)


class LessonExecutor:
    def __init__(self, gemini: GeminiService) -> None:
        self._gemini = gemini
        self._pipeline = GenerationPipeline()
        self._fallback = FallbackPlanner()
        self._retry = RetryRouter()

    async def execute(self, request: LessonRequest) -> ExecutionResult:
        state = ExecutionState()
        try:
            state.update("plan")
            planning_output: PlanningOutput = self._pipeline.plan(request)

            state.update("prompt")
            prompt = self._pipeline.build_prompt(request)

            state.update("generate")
            semantic = await self._gemini.generate_semantic(prompt)

            state.update("validate")
            result = self._pipeline.validate_and_patch(semantic)

            state.update("done")
            return ExecutionResult(
                success=True,
                lesson=planning_output.model_dump(),
                patches=result["patches"]
            )
        except Exception as exc:
            sanitized = _sanitize_error(str(exc))
            logger.warning("lesson_execution_failed", extra={"error": sanitized})
            state.add_error(sanitized)

            def _fallback() -> ExecutionResult:
                fallback_output = self._fallback.run(request)
                return ExecutionResult(
                    success=False,
                    lesson=fallback_output.lesson.model_dump(),
                    patches=[p.model_dump() for p in fallback_output.patches],
                    errors=state.errors
                )

            return self._retry.run(_fallback)
