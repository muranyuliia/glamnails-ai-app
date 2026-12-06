"""Fallback-provider (ЛР5, контрольне розширення варіанта Б).

Якщо основний provider впав або не вклався в timeout, запит обробляє
резервний provider. Користувач отримує контрольовану відповідь, а не помилку.
"""
from __future__ import annotations

import asyncio

from app.core.logging import get_logger
from app.domain.errors import AIProviderError, AITimeoutError
from app.domain.interfaces import StyleProvider
from app.domain.models import RecommendationInput, StylePrediction

logger = get_logger(__name__)


class FallbackStyleProvider:
    """Декоратор над двома провайдерами зі спільним контрактом."""

    name = "fallback"

    def __init__(
        self,
        primary: StyleProvider,
        secondary: StyleProvider,
        timeout_seconds: float = 5.0,
    ) -> None:
        self._primary = primary
        self._secondary = secondary
        self._timeout = timeout_seconds
        self.last_used = primary.name

    @property
    def model_version(self) -> str:
        return getattr(self._primary, "model_version", "unknown")

    async def predict(self, data: RecommendationInput) -> StylePrediction:
        try:
            result = await asyncio.wait_for(
                self._primary.predict(data), timeout=self._timeout
            )
            self.last_used = self._primary.name
            return result
        except asyncio.TimeoutError:
            logger.warning("Primary provider timeout -> fallback")
            reason: Exception = AITimeoutError()
        except AIProviderError as exc:
            logger.warning("Primary provider failed -> fallback: %s", exc.code)
            reason = exc

        try:
            result = await asyncio.wait_for(
                self._secondary.predict(data), timeout=self._timeout
            )
            self.last_used = self._secondary.name
            return result
        except Exception as exc:  # noqa: BLE001
            logger.error("Fallback provider also failed: %s", type(exc).__name__)
            raise reason

    async def health(self) -> bool:
        return await self._primary.health() or await self._secondary.health()
