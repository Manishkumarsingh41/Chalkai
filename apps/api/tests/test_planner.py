import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_PATH))

from app.services.planner.teaching_planner import TeachingPlanner
from app.services.planner.types import ExplanationDepth, TeachingMode


def test_planner_initialization() -> None:
    planner = TeachingPlanner()
    result = planner.execute(
        user_question="Explain recursion",
        topic="recursion",
        mode=TeachingMode("teacher"),
        depth=ExplanationDepth("brief")
    )
    assert result.lesson.steps
    assert result.patches
