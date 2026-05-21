from __future__ import annotations

from app.services.planner.types import DiagramIntent, LessonContext, TeachingStep


class DiagramPlanner:
    def plan(
        self,
        context: LessonContext,
        steps: list[TeachingStep]
    ) -> list[DiagramIntent]:
        intents: list[DiagramIntent] = []
        for step in steps:
            if "diagram" in step.explanation.lower():
                intents.append(
                    DiagramIntent(
                        id=f"diagram-{step.id}",
                        kind="concept",
                        description=f"Diagram for {context.topic} at {step.title}.",
                        rationale="Support explanation with a semantic diagram.",
                        constraints={"topic": context.topic}
                    )
                )
        if not intents:
            intents.append(
                DiagramIntent(
                    id="diagram-overview",
                    kind="overview",
                    description=f"High-level diagram of {context.topic}.",
                    rationale="Provide a mental model before details.",
                    constraints={"topic": context.topic}
                )
            )
        return intents
