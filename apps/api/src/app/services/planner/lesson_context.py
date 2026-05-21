from __future__ import annotations

from app.services.planner.types import ExplanationDepth, LessonContext, TeachingMode


class LessonContextBuilder:
    def build(
        self,
        user_question: str,
        topic: str,
        mode: TeachingMode,
        depth: ExplanationDepth,
        prior_knowledge: str | None = None
    ) -> LessonContext:
        return LessonContext(
            topic=topic,
            user_question=user_question,
            mode=mode,
            depth=depth,
            prior_knowledge=prior_knowledge
        )
