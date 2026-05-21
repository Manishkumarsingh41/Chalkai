from __future__ import annotations

from app.services.orchestration.types import LessonRequest
from app.services.planner.teaching_planner import TeachingPlanner


class FallbackPlanner:
    def __init__(self) -> None:
        self._planner = TeachingPlanner()

    def run(self, request: LessonRequest):
        return self._planner.execute(
            user_question=request.user_question,
            topic=request.topic,
            mode=request.mode,
            depth=request.depth,
            prior_knowledge=request.prior_knowledge
        )
