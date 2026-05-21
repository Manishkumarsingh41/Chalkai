from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass
class RetryRouter:
    max_attempts: int = 2

    def should_retry(self, attempt: int, error: Exception) -> bool:
        return attempt < self.max_attempts

    def run(self, operation: Callable[[], T]) -> T:
        last_error: Exception | None = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                return operation()
            except Exception as exc:
                last_error = exc
                if not self.should_retry(attempt, exc):
                    raise
        raise last_error or RuntimeError("Retry failed")
