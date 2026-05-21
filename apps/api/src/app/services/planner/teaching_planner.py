from __future__ import annotations

from app.services.planner.depth_adapter import DepthAdapter
from app.services.planner.diagram_planner import DiagramPlanner
from app.services.planner.lesson_context import LessonContextBuilder
from app.services.planner.mode_adapter import ModeAdapter
from app.services.planner.patch_composer import PatchComposer
from app.services.planner.step_planner import StepPlanner
from app.services.planner.timeline_builder import TimelineBuilder
from app.services.planner.types import ExplanationDepth, LessonPlan, PlanningOutput, TeachingMode


class TeachingPlanner:
    def __init__(self) -> None:
        self._context_builder = LessonContextBuilder()
        self._mode_adapter = ModeAdapter()
        self._depth_adapter = DepthAdapter()
        self._step_planner = StepPlanner()
        self._diagram_planner = DiagramPlanner()
        self._timeline_builder = TimelineBuilder()
        self._patch_composer = PatchComposer()

    def execute(
        self,
        user_question: str,
        topic: str,
        mode: TeachingMode,
        depth: ExplanationDepth,
        prior_knowledge: str | None = None
    ) -> PlanningOutput:
        context = self._context_builder.build(
            user_question=user_question,
            topic=topic,
            mode=mode,
            depth=depth,
            prior_knowledge=prior_knowledge
        )
        context = self._mode_adapter.adapt(context)
        context = self._depth_adapter.adapt(context)

        steps = self._step_planner.plan(context)
        diagrams = self._diagram_planner.plan(context, steps)
        timeline = self._timeline_builder.build(steps, diagrams)
        emphasis = [context.topic]

        lesson = LessonPlan(
            lesson_id=f"lesson-{context.topic.lower().replace(' ', '-')}",
            context=context,
            steps=steps,
            diagrams=diagrams,
            timeline=timeline,
            emphasis=emphasis,
            metadata=context.metadata
        )
        patches = self._patch_composer.compose(lesson)
        return PlanningOutput(lesson=lesson, patches=patches)
