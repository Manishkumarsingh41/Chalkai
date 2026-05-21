from __future__ import annotations

from app.services.planner.types import DiagramIntent, TeachingStep, TimelineEvent


class TimelineBuilder:
    def build(
        self,
        steps: list[TeachingStep],
        diagrams: list[DiagramIntent]
    ) -> list[TimelineEvent]:
        timeline: list[TimelineEvent] = []
        cursor_ms = 0
        for step in steps:
            duration = 20000
            timeline.append(
                TimelineEvent(
                    id=f"timeline-{step.id}",
                    type="step",
                    ref_id=step.id,
                    start_ms=cursor_ms,
                    duration_ms=duration
                )
            )
            cursor_ms += duration
        for diagram in diagrams:
            duration = 15000
            timeline.append(
                TimelineEvent(
                    id=f"timeline-{diagram.id}",
                    type="diagram",
                    ref_id=diagram.id,
                    start_ms=cursor_ms,
                    duration_ms=duration
                )
            )
            cursor_ms += duration
        return timeline
