from fastapi import APIRouter
from app.core.monitoring import check_api_health
from app.core.memory import get_session_memory_stats

router = APIRouter(tags=["system"])


@router.get("/health")
def health_check():
    """Health check with system metrics."""
    health = check_api_health()
    health['sessions'] = get_session_memory_stats()
    return health

