from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthRead

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthRead)
async def health_check() -> HealthRead:
    return HealthRead(status="ok", environment=settings.ENVIRONMENT)
