from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from app.services.gemini.types import SemanticDelta, SemanticResponse


class ResponseValidationError(Exception):
    pass


FORBIDDEN_KEYS = {
    "svg",
    "geometry",
    "coordinates",
    "points",
    "path",
    "stroke",
    "fill",
    "viewbox",
    "width",
    "height",
    "x",
    "y"
}

FORBIDDEN_PATTERNS = [
    re.compile(r"<\s*svg", re.IGNORECASE),
    re.compile(r"\bpath\s*:\s*M", re.IGNORECASE),
    re.compile(r"\bM\s*[-0-9]", re.IGNORECASE),
    re.compile(r"\bL\s*[-0-9]", re.IGNORECASE),
    re.compile(r"\bC\s*[-0-9]", re.IGNORECASE)
]


class ResponseValidator:
    def validate_response(self, payload: dict[str, Any]) -> SemanticResponse:
        try:
            model = SemanticResponse.model_validate(payload)
        except ValidationError as exc:
            raise ResponseValidationError(str(exc)) from exc
        self._guard(model.model_dump())
        return model

    def validate_delta(self, payload: dict[str, Any]) -> SemanticDelta:
        try:
            model = SemanticDelta.model_validate(payload)
        except ValidationError as exc:
            raise ResponseValidationError(str(exc)) from exc
        self._guard(model.model_dump(exclude_none=True))
        return model

    def _guard(self, payload: dict[str, Any]) -> None:
        self._scan_keys(payload)
        self._scan_values(payload)

    def _scan_keys(self, payload: Any) -> None:
        if isinstance(payload, dict):
            for key, value in payload.items():
                if key.lower() in FORBIDDEN_KEYS:
                    raise ResponseValidationError(
                        f"Forbidden rendering key found: {key}"
                    )
                self._scan_keys(value)
        elif isinstance(payload, list):
            for item in payload:
                self._scan_keys(item)

    def _scan_values(self, payload: Any) -> None:
        if isinstance(payload, dict):
            for value in payload.values():
                self._scan_values(value)
        elif isinstance(payload, list):
            for item in payload:
                self._scan_values(item)
        elif isinstance(payload, str):
            self._check_patterns(payload)

    def _check_patterns(self, text: str) -> None:
        for pattern in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                raise ResponseValidationError(
                    "Forbidden rendering pattern found in content"
                )


__all__ = ["ResponseValidator", "ResponseValidationError"]
