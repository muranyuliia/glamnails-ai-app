"""Router містить лише приймання запиту, виклик service і повернення response (ЛР5, вимога 1)."""
from fastapi import APIRouter, Depends, Request

from app.api.dependencies import get_recommendation_service
from app.domain.models import STYLE_TITLE_UA, ManicureStyle, NailLength, Occasion
from app.domain.models import RecommendationInput
from app.schemas.common import ErrorResponse
from app.schemas.recommend import (
    RecommendRequest,
    RecommendResponse,
    StyleItem,
    StylesResponse,
)
from app.services.recommendation_service import RecommendationService

router = APIRouter(tags=["recommendation"])


@router.post(
    "/recommend",
    response_model=RecommendResponse,
    summary="Підбір стилю манікюру та розрахунок вартості",
    responses={
        422: {"model": ErrorResponse, "description": "Некоректні дані або немає придатного результату"},
        503: {"model": ErrorResponse, "description": "AI-компонент недоступний"},
        504: {"model": ErrorResponse, "description": "Перевищено час очікування AI"},
    },
)
async def recommend(
    payload: RecommendRequest,
    request: Request,
    service: RecommendationService = Depends(get_recommendation_service),
) -> RecommendResponse:
    data = RecommendationInput(
        description=payload.description,
        length=NailLength(payload.length),
        removal_needed=payload.removal_needed,
        occasion=Occasion(payload.occasion) if payload.occasion else None,
    )
    result = await service.recommend(data, request_id=request.state.request_id)
    return RecommendResponse.from_domain(result)


@router.get("/styles", response_model=StylesResponse, summary="Довідник стилів")
async def styles(
    service: RecommendationService = Depends(get_recommendation_service),
) -> StylesResponse:
    """Другий endpoint, що перевикористовує наявний domain-шар (ЛР5, розширення)."""
    items = [
        StyleItem(code=style.value, title=title)
        for style, title in STYLE_TITLE_UA.items()
        if style is not ManicureStyle.UNKNOWN
    ]
    return StylesResponse(styles=items, model_version="v2")
