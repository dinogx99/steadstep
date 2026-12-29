from fastapi import APIRouter, status

from app.core.config import settings

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
def healthcheck() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "steadstep-backend",
        "version": settings.app_version,
    }
