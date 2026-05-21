from typing import Any, Literal

from pydantic import BaseModel, Field

from app.services.planner.types import ExplanationDepth, TeachingMode

ExecutionStage = Literal[
    "init",
    "plan",
    "prompt",
    "generate",
    "validate",
    "compose",
    "stream",
    "done",
    "error"
]


class LessonRequest(BaseModel):
    user_question: str
    topic: str
    mode: TeachingMode
    depth: ExplanationDepth
    prior_knowledge: str | None = None
    constraints: dict[str, Any] = Field(default_factory=dict)


class PromptBundle(BaseModel):
    system: str
    mode: str
    depth: str
    diagram: str
    sequencing: str
    recovery: str


class ExecutionEvent(BaseModel):
    stage: ExecutionStage
    data: dict[str, Any] = Field(default_factory=dict)


class ExecutionResult(BaseModel):
    success: bool
    lesson: dict[str, Any] | None = None
    patches: list[dict[str, Any]] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
