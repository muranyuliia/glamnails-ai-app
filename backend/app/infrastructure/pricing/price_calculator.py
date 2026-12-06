"""Детерміноване правило розрахунку вартості й тривалості.

Це НЕ AI-компонент: звичайні правила доповнюють AI-класифікацію
(ЛР6: роль правил пояснюється окремо).
"""
from __future__ import annotations

from app.domain.models import ManicureStyle, NailLength, PriceEstimate, RecommendationInput

BASE_PRICE_UAH = 450
BASE_MINUTES = 60

STYLE_SURCHARGE: dict[ManicureStyle, int] = {
    ManicureStyle.CLASSIC: 0,
    ManicureStyle.NUDE: 0,
    ManicureStyle.MINIMAL: 60,
    ManicureStyle.MATTE: 70,
    ManicureStyle.FRENCH: 120,
    ManicureStyle.GRADIENT: 150,
    ManicureStyle.GLITTER: 160,
    ManicureStyle.BRIGHT_ART: 250,
    ManicureStyle.UNKNOWN: 0,
}

STYLE_MINUTES: dict[ManicureStyle, int] = {
    ManicureStyle.CLASSIC: 0,
    ManicureStyle.NUDE: 0,
    ManicureStyle.MINIMAL: 10,
    ManicureStyle.MATTE: 10,
    ManicureStyle.FRENCH: 20,
    ManicureStyle.GRADIENT: 25,
    ManicureStyle.GLITTER: 25,
    ManicureStyle.BRIGHT_ART: 45,
    ManicureStyle.UNKNOWN: 0,
}

LENGTH_SURCHARGE: dict[NailLength, int] = {
    NailLength.SHORT: 0,
    NailLength.MEDIUM: 80,
    NailLength.LONG: 160,
}

LENGTH_MINUTES: dict[NailLength, int] = {
    NailLength.SHORT: 0,
    NailLength.MEDIUM: 10,
    NailLength.LONG: 20,
}

REMOVAL_PRICE = 100
REMOVAL_MINUTES = 15


def calculate(data: RecommendationInput, style: ManicureStyle) -> PriceEstimate:
    breakdown = {
        "base": BASE_PRICE_UAH,
        "style": STYLE_SURCHARGE[style],
        "length": LENGTH_SURCHARGE[data.length],
        "removal": REMOVAL_PRICE if data.removal_needed else 0,
    }
    price = sum(breakdown.values())
    minutes = (
        BASE_MINUTES
        + STYLE_MINUTES[style]
        + LENGTH_MINUTES[data.length]
        + (REMOVAL_MINUTES if data.removal_needed else 0)
    )
    return PriceEstimate(price_uah=price, duration_minutes=minutes, breakdown=breakdown)
