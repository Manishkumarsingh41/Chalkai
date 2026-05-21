import sys
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_PATH))

from app.services.orchestration.lesson_executor import LessonExecutor
from app.services.orchestration.types import LessonRequest
from app.services.planner.types import ExplanationDepth, TeachingMode


class FakeGeminiService:
    async def generate_semantic(self, prompt: str) -> dict[str, Any]:
        return {
            "lesson_id": "lesson-1",
            "topic": "recursion",
            "steps": [
                {
                    "id": "s1",
                    "title": "Intro",
                    "explanation": "Explain recursion",
                    "teaching_goal": None,
                    "notes": None,
                    "emphasis": ["recursion"],
                    "pacing_hint": "brief",
                    "replay_seconds": None
                }
            ],
            "diagram_intents": [],
            "board_patches": [],
            "warnings": [],
            "metadata": {}
        }


@pytest.mark.asyncio
async def test_orchestration_pipeline_smoke() -> None:
    executor = LessonExecutor(gemini=FakeGeminiService())
    request = LessonRequest(
        user_question="Explain recursion",
        topic="recursion",
        mode=TeachingMode("teacher"),
        depth=ExplanationDepth("brief")
    )
    result = await executor.execute(request)
    assert result.lesson
    assert result.patches
