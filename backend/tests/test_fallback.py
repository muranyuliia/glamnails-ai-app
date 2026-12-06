"""Тести контрольного розширення: fallback provider і timeout (ЛР5)."""
import asyncio

import pytest

from app.domain.errors import AIProviderError
from app.domain.models import NailLength, Occasion, RecommendationInput, StylePrediction
from app.domain.models import ManicureStyle
from app.infrastructure.providers.fallback_style_provider import FallbackStyleProvider
from app.infrastructure.providers.mock_style_provider import MockStyleProvider

DATA = RecommendationInput("ніжний френч", NailLength.MEDIUM, False, Occasion.WORK)


class SlowProvider:
    name = "slow"
    model_version = "slow-1"

    async def predict(self, data):
        await asyncio.sleep(2)
        return StylePrediction(ManicureStyle.CLASSIC, 1.0, "slow", "slow-1")

    async def health(self):
        return True


async def test_primary_used_when_healthy():
    provider = FallbackStyleProvider(MockStyleProvider(), MockStyleProvider())
    await provider.predict(DATA)
    assert provider.last_used == "mock"


async def test_fallback_used_when_primary_fails():
    provider = FallbackStyleProvider(MockStyleProvider(fail=True), MockStyleProvider())
    result = await provider.predict(DATA)
    assert result.style is ManicureStyle.FRENCH


async def test_timeout_switches_to_fallback():
    provider = FallbackStyleProvider(SlowProvider(), MockStyleProvider(), timeout_seconds=0.2)
    result = await provider.predict(DATA)
    assert result.model_version == "mock-1"


async def test_error_raised_when_both_fail():
    provider = FallbackStyleProvider(MockStyleProvider(fail=True), MockStyleProvider(fail=True))
    with pytest.raises(AIProviderError):
        await provider.predict(DATA)
