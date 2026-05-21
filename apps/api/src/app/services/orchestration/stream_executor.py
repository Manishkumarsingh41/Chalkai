from __future__ import annotations

import asyncio
import logging
import re
from collections.abc import AsyncIterator

from app.services.gemini.streaming import GeminiService
from app.services.orchestration.execution_state import ExecutionState
from app.services.orchestration.fallbacks import FallbackPlanner
from app.services.orchestration.generation_pipeline import GenerationPipeline
from app.services.orchestration.prompt_orchestrator import PromptOrchestrator
from app.services.orchestration.types import ExecutionEvent, LessonRequest
from app.services.planner.types import PlanningOutput

logger = logging.getLogger("chalkai.orchestration")
_KEY_PATTERN = re.compile(r"(key=)[^&\s]+", re.IGNORECASE)


def _sanitize_error(message: str) -> str:
    return _KEY_PATTERN.sub(r"\1REDACTED", message)


class StreamExecutor:
    def __init__(self, gemini: GeminiService) -> None:
        self._gemini = gemini
        self._pipeline = GenerationPipeline()
        self._fallback = FallbackPlanner()
        self._prompt_orchestrator = PromptOrchestrator()

    async def execute(
        self,
        request: LessonRequest,
        cancel_event: asyncio.Event | None = None
    ) -> AsyncIterator[ExecutionEvent]:
        state = ExecutionState()
        state.update("plan")
        planning_output: PlanningOutput = self._pipeline.plan(request)
        yield ExecutionEvent(stage="plan", data=planning_output.model_dump())

        state.update("prompt")
        bundle = self._prompt_orchestrator.build(request.mode, request.depth)
        prompt = self._prompt_orchestrator.assemble(bundle, request.user_question)
        yield ExecutionEvent(stage="prompt", data={"prompt": prompt})

        state.update("stream")
        try:
            async for event in self._gemini.stream_semantic(
                prompt,
                cancel_event=cancel_event
            ):
                yield ExecutionEvent(stage="stream", data=event.data)
        except Exception as exc:
            sanitized = _sanitize_error(str(exc))
            logger.warning("stream_failed", extra={"error": sanitized})
            state.add_error(sanitized)
            fallback_output = self._fallback.run(request)
            yield ExecutionEvent(
                stage="error",
                data={
                    "errors": state.errors,
                    "lesson": fallback_output.lesson.model_dump(),
                    "patches": [p.model_dump() for p in fallback_output.patches]
                }
            )
        finally:
            state.update("done")
            yield ExecutionEvent(stage="done", data={"errors": state.errors})
