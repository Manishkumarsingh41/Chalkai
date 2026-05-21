from typing import Any, Literal

from pydantic import BaseModel, Field


class TeachingStep(BaseModel):
    id: str
    title: str
    explanation: str
    teaching_goal: str | None = None
    notes: str | None = None


class DiagramIntent(BaseModel):
    id: str
    kind: str
    description: str
    constraints: dict[str, Any] = Field(default_factory=dict)


class BoardPatch(BaseModel):
    id: str
    op: Literal["add", "update", "remove", "annotate"]
    target: str
    payload: dict[str, Any] = Field(default_factory=dict)


class SemanticResponse(BaseModel):
    lesson_id: str
    topic: str
    steps: list[TeachingStep]
    diagram_intents: list[DiagramIntent] = Field(default_factory=list)
    board_patches: list[BoardPatch] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SemanticDelta(BaseModel):
    steps: list[TeachingStep] | None = None
    diagram_intents: list[DiagramIntent] | None = None
    board_patches: list[BoardPatch] | None = None
    warnings: list[str] | None = None
    metadata: dict[str, Any] | None = None


class StreamPayload(BaseModel):
    type: Literal["delta", "final", "error"]
    delta: SemanticDelta | None = None
    response: SemanticResponse | None = None
    message: str | None = None


class StreamEvent(BaseModel):
    kind: Literal["chunk", "partial", "final", "error"]
    data: dict[str, Any] = Field(default_factory=dict)
