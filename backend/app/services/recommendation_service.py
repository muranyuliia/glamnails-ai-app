"""Прикладний сценарій: опис побажань -> стиль -> вартість і тривалість.

Service не знає про FastAPI, HTTP і конкретний ML SDK (ЛР5, вимоги 1-3).
"""
from __future__ import annotations

import time
import uuid

from app.core.logging import get_logger
from app.domain.errors import NoUsableResultError, ValidationError
from app.domain.interfaces import StyleProvider
from app.domain.models import (
    STYLE_TITLE_UA,
    ManicureStyle,
    Recommendation,
    RecommendationInput,
)
from app.infrastructure.pricing import price_calculator

logger = get_logger(__name__)

MIN_DESCRIPTION_LEN = 3
MAX_DESCRIPTION_LEN = 500

ADVICE_UNKNOWN = [
    "Вкажіть бажаний колір або відтінок",
    "Додайте стиль: френч, градієнт, мінімалізм, матове, блискітки",
    "Опишіть привід: щодня, робота, свято, весілля",
]

EXPLANATION = {
    ManicureStyle.FRENCH: "В описі переважають ознаки французького манікюру.",
    ManicureStyle.GRADIENT: "Опис вказує на плавний перехід кольору.",
    ManicureStyle.MINIMAL: "Опис відповідає стриманому мінімалістичному дизайну.",
    ManicureStyle.BRIGHT_ART: "Опис містить ознаки складного художнього розпису.",
    ManicureStyle.CLASSIC: "Опис відповідає однотонному класичному покриттю.",
    ManicureStyle.MATTE: "Опис вказує на матову текстуру покриття.",
    ManicureStyle.GLITTER: "Опис містить ознаки глітеру та мерехтіння.",
    ManicureStyle.NUDE: "Опис відповідає натуральній нюдовій гамі.",
}


class RecommendationService:
    def __init__(self, provider: StyleProvider) -> None:
        self._provider = provider

    @staticmethod
    def _validate(data: RecommendationInput) -> RecommendationInput:
        text = (data.description or "").strip()
        if len(text) < MIN_DESCRIPTION_LEN:
            raise ValidationError(
                "Опис занадто короткий: потрібно щонайменше 3 символи",
                field="description",
            )
        if len(text) > MAX_DESCRIPTION_LEN:
            raise ValidationError(
                "Опис занадто довгий: максимум 500 символів", field="description"
            )
        if not any(ch.isalpha() for ch in text):
            raise ValidationError(
                "Опис має містити текст, а не лише символи чи цифри",
                field="description",
            )
        return RecommendationInput(
            description=text,
            length=data.length,
            removal_needed=data.removal_needed,
            occasion=data.occasion,
        )

    async def recommend(
        self, data: RecommendationInput, request_id: str | None = None
    ) -> Recommendation:
        request_id = request_id or str(uuid.uuid4())
        started = time.perf_counter()

        clean = self._validate(data)
        prediction = await self._provider.predict(clean)

        if not prediction.is_confident:
            # AI відпрацював, але придатного результату немає (ЛР6/ЛР7)
            raise NoUsableResultError(advice=ADVICE_UNKNOWN)

        price = price_calculator.calculate(clean, prediction.style)
        elapsed_ms = int((time.perf_counter() - started) * 1000)

        logger.info(
            "request_id=%s style=%s confidence=%.3f ms=%d",
            request_id,
            prediction.style.value,
            prediction.confidence,
            elapsed_ms,
        )

        return Recommendation(
            style=prediction.style,
            style_title=STYLE_TITLE_UA[prediction.style],
            confidence=prediction.confidence,
            price=price,
            explanation=EXPLANATION.get(prediction.style, ""),
            advice=self._advice(clean, prediction.style),
            model_version=prediction.model_version,
            processing_ms=elapsed_ms,
            request_id=request_id,
        )

    @staticmethod
    def _advice(data: RecommendationInput, style: ManicureStyle) -> list[str]:
        tips: list[str] = []
        if data.removal_needed:
            tips.append("Врахуйте додатково 15 хв на зняття старого покриття")
        if style is ManicureStyle.BRIGHT_ART:
            tips.append("Складний розпис краще планувати на довшу або середню довжину")
        if style is ManicureStyle.MINIMAL and data.length.value == "long":
            tips.append("Мінімалізм виразніше виглядає на короткій довжині")
        if not tips:
            tips.append("Орієнтовні ціна і час; фінальну вартість підтверджує майстер")
        return tips
