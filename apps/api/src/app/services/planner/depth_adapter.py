from __future__ import annotations

from app.services.planner.types import ExplanationDepth, LessonContext

DEPTH_RULES: dict[ExplanationDepth, dict] = {
    "simple": {"max_steps": 3, "detail": "minimal"},
    "brief": {"max_steps": 4, "detail": "concise"},
    "standard": {"max_steps": 6, "detail": "balanced"},
    "long": {"max_steps": 8, "detail": "expanded"},
    "deep": {"max_steps": 10, "detail": "comprehensive"}
}


class DepthAdapter:
    def adapt(self, context: LessonContext) -> LessonContext:
        rules = DEPTH_RULES.get(context.depth, DEPTH_RULES["standard"])
        context.metadata = {**context.metadata, **rules}
        return context
