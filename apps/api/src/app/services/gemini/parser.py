from __future__ import annotations

import json

from app.services.gemini.types import StreamEvent, StreamPayload
from app.services.gemini.validator import ResponseValidationError, ResponseValidator


class StreamingParser:
    def __init__(self, validator: ResponseValidator) -> None:
        self._validator = validator
        self._buffer = ""

    def feed(self, chunk: str) -> list[StreamEvent]:
        self._buffer += chunk
        lines = self._buffer.split("\n")
        self._buffer = lines.pop()
        events: list[StreamEvent] = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith(":"):
                continue
            if line.startswith("data:"):
                line = line[5:].strip()
            if not line:
                continue
            events.append(self._parse_line(line))
        return events

    def flush(self) -> list[StreamEvent]:
        if not self._buffer.strip():
            return []
        events = [self._parse_line(self._buffer.strip())]
        self._buffer = ""
        return events

    def _parse_line(self, line: str) -> StreamEvent:
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ResponseValidationError(
                f"Malformed stream payload: {exc}"
            ) from exc

        parsed = StreamPayload.model_validate(payload)
        if parsed.type == "delta" and parsed.delta:
            self._validator.validate_delta(parsed.delta.model_dump())
            return StreamEvent(kind="partial", data=parsed.delta.model_dump())
        if parsed.type == "final" and parsed.response:
            self._validator.validate_response(parsed.response.model_dump())
            return StreamEvent(kind="final", data=parsed.response.model_dump())
        if parsed.type == "error":
            return StreamEvent(kind="error", data={"message": parsed.message})
        raise ResponseValidationError("Stream payload missing required fields")
