from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

import httpx

from app.services.gemini.validator import ResponseValidationError

T = TypeVar("T")


class RetryPolicy:
    def __init__(
        self,
        max_retries: int = 3,
        base_delay_s: float = 0.5,
        max_delay_s: float = 4.0
    ) -> None:
        self.max_retries = max_retries
        self.base_delay_s = base_delay_s
        self.max_delay_s = max_delay_s

    def should_retry(self, exc: Exception) -> bool:
        return isinstance(exc, httpx.HTTPError | ResponseValidationError)


async def run_with_retries(
    operation: Callable[[], Awaitable[T]],
    policy: RetryPolicy
) -> T:
    last_error: Exception | None = None
    for attempt in range(policy.max_retries + 1):
        try:
            return await operation()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            last_error = exc
            if not policy.should_retry(exc) or attempt >= policy.max_retries:
                raise
            delay = min(policy.base_delay_s * (2**attempt), policy.max_delay_s)
            await asyncio.sleep(delay)
    raise last_error or RuntimeError("Retry failed")
