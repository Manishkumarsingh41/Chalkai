from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator

from app.services.gemini.client import GeminiClient
from app.services.gemini.parser import StreamingParser
from app.services.gemini.patch_adapter import PatchAdapter
from app.services.gemini.prompts import build_prompt
from app.services.gemini.recovery import RetryPolicy, run_with_retries
from app.services.gemini.types import StreamEvent
from app.services.gemini.validator import ResponseValidationError, ResponseValidator

logger = logging.getLogger("chalkai.gemini")


class GeminiService:
    def __init__(
        self,
        client: GeminiClient,
        validator: ResponseValidator,
        patch_adapter: PatchAdapter,
        retry_policy: RetryPolicy | None = None
    ) -> None:
        self._client = client
        self._validator = validator
        self._patch_adapter = patch_adapter
        self._retry = retry_policy or RetryPolicy()

    async def stream_semantic(
        self,
        user_input: str,
        cancel_event: asyncio.Event | None = None
    ) -> AsyncIterator[StreamEvent]:
        prompt = build_prompt(user_input)
        parser = StreamingParser(self._validator)

        async def _stream() -> AsyncIterator[StreamEvent]:
            async for line in self._client.generate_stream(prompt):
                if cancel_event and cancel_event.is_set():
                    logger.info("gemini_stream_cancelled", extra={"stage": "stream"})
                    raise asyncio.CancelledError()
                for event in parser.feed(line):
                    yield event
            for event in parser.flush():
                yield event

        try:
            async for event in _stream():
                if event.kind == "final":
                    patches = self._patch_adapter.to_patches(
                        self._validator.validate_response(event.data)
                    )
                    yield StreamEvent(
                        kind="final",
                        data={"semantic": event.data, "patches": [p.model_dump() for p in patches]}
                    )
                else:
                    yield event
        except ResponseValidationError as exc:
            logger.warning(
                "gemini_validation_error",
                extra={"message": str(exc)}
            )
            raise

    async def generate_semantic(self, user_input: str) -> dict:
        prompt = build_prompt(user_input)

        async def _call() -> dict:
            payload = await self._client.generate(prompt)
            return payload

        result = await run_with_retries(_call, self._retry)
        return result
