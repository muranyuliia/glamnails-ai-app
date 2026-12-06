"""Детермінована fake-реалізація StyleProvider (ЛР5: друга реалізація інтерфейсу).

Використовується в автоматизованих тестах та в debug-режимі, щоб перевіряти
прикладну логіку без реальної моделі й без мережі.
"""
from __future__ import annotations

from app.domain.errors import AIProviderError
from app.domain.models import ManicureStyle, RecommendationInput, StylePrediction

_KEYWORDS: list[tuple[str, ManicureStyle]] = [
    ("френч", ManicureStyle.FRENCH),
    ("градієнт", ManicureStyle.GRADIENT),
    ("омбре", ManicureStyle.GRADIENT),
    ("мінімал", ManicureStyle.MINIMAL),
    ("яскрав", ManicureStyle.BRIGHT_ART),
    ("малюн", ManicureStyle.BRIGHT_ART),
    ("мат", ManicureStyle.MATTE),
    ("блиск", ManicureStyle.GLITTER),
    ("глітер", ManicureStyle.GLITTER),
    ("нюд", ManicureStyle.NUDE),
    ("однотон", ManicureStyle.CLASSIC),
]


class MockStyleProvider:
    name = "mock"
    model_version = "mock-1"

    def __init__(self, *, fail: bool = False, confidence: float = 0.91) -> None:
        self._fail = fail
        self._confidence = confidence

    async def predict(self, data: RecommendationInput) -> StylePrediction:
        if self._fail:
            raise AIProviderError("Контрольований збій mock-провайдера")
        text = data.description.lower()
        style = ManicureStyle.UNKNOWN
        for key, value in _KEYWORDS:
            if key in text:
                style = value
                break
        return StylePrediction(
            style=style,
            confidence=self._confidence if style is not ManicureStyle.UNKNOWN else 0.21,
            model_name="keyword_mock",
            model_version=self.model_version,
            alternatives=[],
        )

    async def health(self) -> bool:
        return not self._fail
