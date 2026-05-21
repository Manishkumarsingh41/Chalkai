from __future__ import annotations

from app.services.planner.types import (
    BoardPatch,
    DiagramIntent,
    LessonPlan,
    TeachingStep,
    TimelineEvent,
)


class PatchComposer:
    def compose(
        self,
        lesson: LessonPlan
    ) -> list[BoardPatch]:
        patches: list[BoardPatch] = []
        patches.extend(self._step_patches(lesson.steps))
        patches.extend(self._diagram_patches(lesson.diagrams))
        patches.extend(self._timeline_patches(lesson.timeline))
        patches.extend(self._emphasis_patches(lesson.emphasis))
        return sorted(patches, key=lambda patch: patch.id)

    def _step_patches(self, steps: list[TeachingStep]) -> list[BoardPatch]:
        return [
            BoardPatch(
                id=f"patch-step-{step.id}",
                op="add",
                target="teaching_step",
                payload=step.model_dump()
            )
            for step in steps
        ]

    def _diagram_patches(self, diagrams: list[DiagramIntent]) -> list[BoardPatch]:
        return [
            BoardPatch(
                id=f"patch-diagram-{diagram.id}",
                op="add",
                target="diagram_intent",
                payload=diagram.model_dump()
            )
            for diagram in diagrams
        ]

    def _timeline_patches(self, timeline: list[TimelineEvent]) -> list[BoardPatch]:
        return [
            BoardPatch(
                id=f"patch-timeline-{event.id}",
                op="add",
                target="timeline_event",
                payload=event.model_dump()
            )
            for event in timeline
        ]

    def _emphasis_patches(self, emphasis: list[str]) -> list[BoardPatch]:
        return [
            BoardPatch(
                id=f"patch-emphasis-{idx}",
                op="annotate",
                target="emphasis",
                payload={"topic": item}
            )
            for idx, item in enumerate(emphasis, start=1)
        ]
