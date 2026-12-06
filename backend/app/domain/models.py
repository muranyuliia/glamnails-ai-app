"""Domain-моделі. Не залежать від FastAPI, Pydantic-схем і конкретного AI SDK."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class NailLength(str, Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"


class Occasion(str, Enum):
    EVERYDAY = "everyday"
    WORK = "work"
    PARTY = "party"
    WEDDING = "wedding"


class ManicureStyle(str, Enum):
    FRENCH = "french"
    GRADIENT = "gradient"
    MINIMAL = "minimal"
    BRIGHT_ART = "bright_art"
    CLASSIC = "classic"
    # Класи, додані у v2 (ЛР6, варіант А)
    MATTE = "matte"
    GLITTER = "glitter"
    NUDE = "nude"
    # Службове значення: модель не впевнена у відповіді
    UNKNOWN = "unknown"


STYLE_TITLE_UA: dict[ManicureStyle, str] = {
    ManicureStyle.FRENCH: "Френч",
    ManicureStyle.GRADIENT: "Градієнт (омбре)",
    ManicureStyle.MINIMAL: "Мінімалізм",
    ManicureStyle.BRIGHT_ART: "Яскравий арт",
    ManicureStyle.CLASSIC: "Класичне однотонне покриття",
    ManicureStyle.MATTE: "Матове покриття",
    ManicureStyle.GLITTER: "Глітер / блискітки",
    ManicureStyle.NUDE: "Нюд",
    ManicureStyle.UNKNOWN: "Стиль не визначено",
}


@dataclass(frozen=True)
class RecommendationInput:
    """Вхідні дані сценарію після валідації."""

    description: str
    length: NailLength
    removal_needed: bool
    occasion: Occasion | None = None  # додаткова ознака, зʼявилася у v2 (ЛР6)


@dataclass(frozen=True)
class StylePrediction:
    """Результат роботи AI-компонента."""

    style: ManicureStyle
    confidence: float
    model_name: str
    model_version: str
    alternatives: list[tuple[ManicureStyle, float]] = field(default_factory=list)

    @property
    def is_confident(self) -> bool:
        return self.style is not ManicureStyle.UNKNOWN


@dataclass(frozen=True)
class PriceEstimate:
    price_uah: int
    duration_minutes: int
    breakdown: dict[str, int]


@dataclass(frozen=True)
class Recommendation:
    """Повний результат сценарію, який повертається мобільному клієнту."""

    style: ManicureStyle
    style_title: str
    confidence: float
    price: PriceEstimate
    explanation: str
    advice: list[str]
    model_version: str
    processing_ms: int
    request_id: str
