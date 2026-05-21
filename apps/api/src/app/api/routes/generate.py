from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings
from app.services.gemini.client import GeminiClient
from app.services.gemini.patch_adapter import PatchAdapter
from app.services.gemini.recovery import RetryPolicy
from app.services.gemini.streaming import GeminiService
from app.services.gemini.validator import ResponseValidator
from app.services.orchestration.lesson_executor import LessonExecutor
from app.services.orchestration.types import LessonRequest

router = APIRouter(prefix="/generate", tags=["runtime"])


def _build_executor() -> LessonExecutor:
    settings = get_settings()
    client = GeminiClient(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        base_url=settings.gemini_base_url,
        timeout_s=settings.gemini_timeout_s
    )
    service = GeminiService(
        client=client,
        validator=ResponseValidator(),
        patch_adapter=PatchAdapter(),
        retry_policy=RetryPolicy(max_retries=settings.gemini_max_retries)
    )
    return LessonExecutor(gemini=service)


@router.post("")
async def generate_lesson(request: LessonRequest):
    executor = _build_executor()
    result = await executor.execute(request)
    return result.model_dump()
