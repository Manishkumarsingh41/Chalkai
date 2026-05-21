from typing import Any, Literal

from pydantic import BaseModel, Field

TeachingMode = Literal[
    "teacher",
    "friend",
    "mentor",
    "interviewer",
    "beginner"
]

ExplanationDepth = Literal["simple", "brief", "standard", "long", "deep"]


class LessonContext(BaseModel):
    topic: str
    user_question: str
    mode: TeachingMode = "teacher"
    depth: ExplanationDepth = "standard"
    prior_knowledge: str | None = None
    constraints: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class TeachingStep(BaseModel):
    id: str
    title: str
    explanation: str
    emphasis: list[str] = Field(default_factory=list)
    pacing_hint: str | None = None
    replay_seconds: int | None = None


class DiagramIntent(BaseModel):
    id: str
    kind: str
    description: str
    rationale: str
    constraints: dict[str, Any] = Field(default_factory=dict)


class TimelineEvent(BaseModel):
    id: str
    type: Literal["step", "diagram", "annotation"]
    ref_id: str
    start_ms: int
    duration_ms: int


class BoardPatch(BaseModel):
    id: str
    op: Literal["add", "update", "remove", "annotate"]
    target: str
    payload: dict[str, Any] = Field(default_factory=dict)


class LessonPlan(BaseModel):
    lesson_id: str
    context: LessonContext
    steps: list[TeachingStep]
    diagrams: list[DiagramIntent]
    timeline: list[TimelineEvent]
    emphasis: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class PlanningOutput(BaseModel):
    lesson: LessonPlan
    patches: list[BoardPatch]
    annotations: list[str] = Field(default_factory=list)
