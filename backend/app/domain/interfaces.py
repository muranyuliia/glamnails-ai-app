"""Інтерфейси зовнішніх залежностей (ЛР5, вимога 4).

Конкретний ML/AI SDK використовується тільки в інфраструктурних реалізаціях.
"""
from typing import Protocol, runtime_checkable

from app.domain.models import RecommendationInput, StylePrediction


@runtime_checkable
class StyleProvider(Protocol):
    """Контракт AI-компонента визначення стилю манікюру."""

    name: str

    async def predict(self, data: RecommendationInput) -> StylePrediction:
        """Повертає прогноз стилю або підіймає AIProviderError."""
        ...

    async def health(self) -> bool:
        """Перевірка готовності зовнішньої залежності (ЛР5, розширення)."""
        ...
