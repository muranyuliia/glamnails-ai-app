"""Реальна реалізація StyleProvider на базі scikit-learn (ЛР5: RealProvider).

Конкретна ML-бібліотека використовується ТІЛЬКИ тут. Service працює з інтерфейсом.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import joblib

from app.core.logging import get_logger
from app.domain.errors import AIProviderError
from app.domain.models import ManicureStyle, RecommendationInput, StylePrediction

logger = get_logger(__name__)


def compose_v2_text(text: str, length: str, occasion: str) -> str:
    """Має збігатися з ml/train_model.py."""
    return f"{text} __len_{length} __occ_{occasion}"


class MlStyleProvider:
    """model_version: 'v1' — базова модель ЛР2, 'v2' — розширена модель ЛР6."""

    name = "ml"

    def __init__(
        self,
        model_path: Path,
        model_version: str,
        confidence_threshold: float,
    ) -> None:
        self._model_path = model_path
        self.model_version = model_version
        self._threshold = confidence_threshold if model_version == "v2" else 0.0
        self._pipeline = None

    def _load(self):
        if self._pipeline is None:
            if not self._model_path.exists():
                raise AIProviderError(
                    "Файл моделі не знайдено. Виконайте: python ml/train_model.py"
                )
            try:
                self._pipeline = joblib.load(self._model_path)
            except Exception as exc:  # noqa: BLE001
                logger.error("Не вдалося завантажити модель: %s", type(exc).__name__)
                raise AIProviderError("Помилка завантаження моделі") from exc
        return self._pipeline

    def _predict_sync(self, data: RecommendationInput) -> StylePrediction:
        pipe = self._load()
        if self.model_version == "v1":
            text = data.description
        else:
            text = compose_v2_text(
                data.description,
                data.length.value,
                (data.occasion.value if data.occasion else "everyday"),
            )
        proba = pipe.predict_proba([text])[0]
        classes = list(pipe.classes_)
        ranked = sorted(zip(classes, proba), key=lambda p: p[1], reverse=True)
        top_label, top_conf = ranked[0]

        style = ManicureStyle(top_label)
        # v2: невпевнений результат не видається за готову відповідь (ЛР6)
        if float(top_conf) < self._threshold:
            style = ManicureStyle.UNKNOWN

        return StylePrediction(
            style=style,
            confidence=round(float(top_conf), 4),
            model_name="tfidf_char_nb",
            model_version=self.model_version,
            alternatives=[
                (ManicureStyle(lbl), round(float(p), 4)) for lbl, p in ranked[1:4]
            ],
        )

    async def predict(self, data: RecommendationInput) -> StylePrediction:
        try:
            return await asyncio.to_thread(self._predict_sync, data)
        except AIProviderError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.error("Збій AI-провайдера: %s", type(exc).__name__)
            raise AIProviderError() from exc

    async def health(self) -> bool:
        try:
            self._load()
            return True
        except AIProviderError:
            return False
