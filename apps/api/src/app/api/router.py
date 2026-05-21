from fastapi import APIRouter

from app.api.routes import generate, stream
from app.api.routers import health, ws

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(ws.router)
api_router.include_router(generate.router)
api_router.include_router(stream.router)
