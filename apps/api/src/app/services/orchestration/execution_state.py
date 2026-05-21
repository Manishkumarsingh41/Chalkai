from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.services.orchestration.types import ExecutionStage


@dataclass
class ExecutionState:
    stage: ExecutionStage = "init"
    metadata: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def update(self, stage: ExecutionStage, **data: Any) -> None:
        self.stage = stage
        self.metadata.update(data)

    def add_error(self, message: str) -> None:
        self.errors.append(message)
