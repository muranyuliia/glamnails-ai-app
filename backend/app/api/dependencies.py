"""Composition root: збирання service та provider через FastAPI Depends (ЛР5, вимога 6)."""
from __future__ import annotations

from functools import lru_cache

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.domain.interfaces import StyleProvider
from app.infrastructure.providers.fallback_style_provider import FallbackStyleProvider
from app.infrastructure.providers.ml_style_provider import MlStyleProvider
from app.infrastructure.providers.mock_style_provider import MockStyleProvider
from app.services.recommendation_service import RecommendationService


@lru_cache
def _build_provider() -> StyleProvider:
    settings = get_settings()
    if settings.style_provider == "mock":
        return MockStyleProvider()

    model_path = (
        settings.model_path_v1 if settings.model_version == "v1" else settings.model_path_v2
    )
    primary: StyleProvider = MlStyleProvider(
        model_path=model_path,
        model_version=settings.model_version,
        confidence_threshold=settings.confidence_threshold,
    )
    if settings.enable_fallback:
        return FallbackStyleProvider(
            primary=primary,
            secondary=MockStyleProvider(),
            timeout_seconds=settings.provider_timeout_seconds,
        )
    return primary


def get_style_provider() -> StyleProvider:
    return _build_provider()


def get_recommendation_service(
    provider: StyleProvider = Depends(get_style_provider),
) -> RecommendationService:
    return RecommendationService(provider)


def get_app_settings() -> Settings:
    return get_settings()
