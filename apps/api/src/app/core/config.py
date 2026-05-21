import os
from functools import lru_cache

from pydantic import BaseModel


class Settings(BaseModel):
    environment: str = os.getenv("ENVIRONMENT", "local")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-pro")
    gemini_base_url: str = os.getenv(
        "GEMINI_BASE_URL",
        "https://generativelanguage.googleapis.com/v1beta"
    )
    gemini_timeout_s: float = float(os.getenv("GEMINI_TIMEOUT_S", "60"))
    gemini_max_retries: int = int(os.getenv("GEMINI_MAX_RETRIES", "3"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
