"""Тести прикладної логіки без реальної моделі та мережі (ЛР5, вимога 7)."""
import pytest

from app.domain.errors import AIProviderError, NoUsableResultError, ValidationError
from app.domain.models import ManicureStyle, NailLength, Occasion, RecommendationInput
from app.infrastructure.providers.mock_style_provider import MockStyleProvider
from app.services.recommendation_service import RecommendationService


def _inp(text="ніжний френч", length=NailLength.MEDIUM, removal=False):
    return RecommendationInput(text, length, removal, Occasion.WEDDING)


async def test_successful_scenario_returns_style_and_price():
    service = RecommendationService(MockStyleProvider())
    result = await service.recommend(_inp())
    assert result.style is ManicureStyle.FRENCH
    assert result.price.price_uah > 0
    assert result.request_id


async def test_empty_description_is_rejected():
    service = RecommendationService(MockStyleProvider())
    with pytest.raises(ValidationError) as exc:
        await service.recommend(_inp("  "))
    assert exc.value.field == "description"


async def test_description_without_letters_is_rejected():
    service = RecommendationService(MockStyleProvider())
    with pytest.raises(ValidationError):
        await service.recommend(_inp("12345 !!!"))


async def test_unknown_style_raises_no_usable_result():
    service = RecommendationService(MockStyleProvider())
    with pytest.raises(NoUsableResultError) as exc:
        await service.recommend(_inp("щось незрозуміле зовсім"))
    assert exc.value.advice


async def test_provider_failure_is_propagated_as_domain_error():
    service = RecommendationService(MockStyleProvider(fail=True))
    with pytest.raises(AIProviderError):
        await service.recommend(_inp())


async def test_removal_adds_advice_and_cost():
    service = RecommendationService(MockStyleProvider())
    without = await service.recommend(_inp(removal=False))
    with_removal = await service.recommend(_inp(removal=True))
    assert with_removal.price.price_uah == without.price.price_uah + 100
    assert any("зняття" in tip for tip in with_removal.advice)
