from __future__ import annotations

from app.services.planner.types import LessonContext, TeachingStep


class StepPlanner:
    def plan(self, context: LessonContext) -> list[TeachingStep]:
        max_steps = int(context.metadata.get("max_steps", 6))
        steps: list[TeachingStep] = []
        for idx in range(1, max_steps + 1):
            steps.append(
                TeachingStep(
                    id=f"step-{idx}",
                    title=f"Step {idx}",
                    explanation=f"Explain {context.topic} at step {idx}.",
                    emphasis=[context.topic],
                    pacing_hint=context.metadata.get("detail", "balanced")
                )
            )
        return steps
