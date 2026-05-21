from __future__ import annotations

from app.services.planner.types import LessonContext, TeachingMode

MODE_TONE: dict[TeachingMode, str] = {
    "teacher": "Clear, structured, confident.",
    "friend": "Casual, encouraging, concise.",
    "mentor": "Strategic, reflective, guiding.",
    "interviewer": "Socratic, probing, stepwise.",
    "beginner": "Gentle, foundational, low jargon.",
}


class ModeAdapter:
    def adapt(self, context: LessonContext) -> LessonContext:
        context.metadata = {"tone": MODE_TONE.get(context.mode, "Clear and direct.")}
        return context
