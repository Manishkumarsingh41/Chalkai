import sys
from pathlib import Path
from typing import AsyncIterator

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_PATH))

from app.services.gemini.client import GeminiClient
from app.services.gemini.patch_adapter import PatchAdapter
from app.services.gemini.streaming import GeminiService
from app.services.gemini.validator import ResponseValidator


class FakeGeminiClient(GeminiClient):
    def __init__(self) -> None:
        super().__init__(api_key="test", model="gemini-2.5-pro", base_url="https://test")

    async def generate_stream(self, prompt: str) -> AsyncIterator[str]:
        payload = {
            "type": "final",
            "response": {
                "lesson_id": "lesson-1",
                "topic": "algebra",
                "steps": [
                    {
                        "id": "s1",
                        "title": "Intro",
                        "explanation": "Explain algebra basics",
                        "teaching_goal": None,
                        "notes": None,
                        "emphasis": ["algebra"],
                        "pacing_hint": "brief",
                        "replay_seconds": None
                    }
                ],
                "diagram_intents": [],
                "board_patches": [],
                "warnings": [],
                "metadata": {}
            }
        }
        yield f"{payload}\n"


@pytest.mark.asyncio
async def test_streaming_runtime_smoke() -> None:
    service = GeminiService(
        client=FakeGeminiClient(),
        validator=ResponseValidator(),
        patch_adapter=PatchAdapter()
    )

    events = []
    async for event in service.stream_semantic("Explain algebra"):
        events.append(event)

    assert events
    assert events[-1].kind == "final"
    assert "patches" in events[-1].data


def test_gemini_service_initialization() -> None:
    service = GeminiService(
        client=FakeGeminiClient(),
        validator=ResponseValidator(),
        patch_adapter=PatchAdapter()
    )
    assert service is not None
