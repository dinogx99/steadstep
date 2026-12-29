from fastapi import APIRouter

from app.api.ai import router as ai_router
from app.api.auth import router as auth_router
from app.api.daily_logs import router as daily_logs_router
from app.api.goals import router as goals_router
from app.api.habits import router as habits_router
from app.api.me import router as me_router
from app.api.user_settings import router as settings_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(me_router, tags=["users"])
api_router.include_router(me_router, prefix="/auth", tags=["users"])
api_router.include_router(settings_router, prefix="/settings", tags=["settings"])
api_router.include_router(goals_router, prefix="/goals", tags=["goals"])
api_router.include_router(habits_router, prefix="/habits", tags=["habits"])
api_router.include_router(daily_logs_router, prefix="/daily-logs", tags=["daily-logs"])
api_router.include_router(ai_router, prefix="/ai", tags=["ai"])
