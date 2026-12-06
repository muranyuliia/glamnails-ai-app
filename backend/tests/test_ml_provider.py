"""Перевірка реального AI-провайдера та різниці v1/v2 (ЛР6, етап 5)."""
import pytest

from app.core.config import get_settings
from app.domain.models import ManicureStyle, NailLength, Occasion, RecommendationInput
from app.infrastructure.providers.ml_style_provider import MlStyleProvider

settings = get_settings()
pytestmark = pytest.mark.skipif(
    not settings.model_path_v2.exists(), reason="Модель не навчено: python ml/train_model.py"
)


def _provider(version="v2"):
    path = settings.model_path_v1 if version == "v1" else settings.model_path_v2
    return MlStyleProvider(path, version, settings.confidence_threshold)


async def test_v2_recognizes_new_class_matte():
    pred = await _provider("v2").predict(
        RecommendationInput("матове чорне покриття", NailLength.SHORT, False, Occasion.PARTY)
    )
    assert pred.style is ManicureStyle.MATTE


async def test_v1_cannot_return_classes_added_in_v2():
    pred = await _provider("v1").predict(
        RecommendationInput("матове чорне покриття", NailLength.SHORT, False, Occasion.PARTY)
    )
    assert pred.style is not ManicureStyle.MATTE


async def test_v2_returns_unknown_for_unclear_input():
    pred = await _provider("v2").predict(
        RecommendationInput("qqqq wwww eeee", NailLength.SHORT, False, Occasion.WORK)
    )
    assert pred.style is ManicureStyle.UNKNOWN


async def test_health_true_when_model_present():
    assert await _provider("v2").health() is True
