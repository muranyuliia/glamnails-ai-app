from fastapi import APIRouter, Depends

from app.api.dependencies import get_app_settings, get_style_provider
from app.core.config import Settings
from app.domain.interfaces import StyleProvider
from app.schemas.common import HealthResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse, summary="Health Check")
async def health(
    settings: Settings = Depends(get_app_settings),
    provider: StyleProvider = Depends(get_style_provider),
) -> HealthResponse:
    """Перевірка доступності сервісу та готовності AI-компонента."""
    return HealthResponse(
        status="ok",
        app_version=settings.app_version,
        model_version=settings.model_version,
        provider=provider.name,
        ai_ready=await provider.health(),
    )
