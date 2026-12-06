"""Pydantic request/response schemas. Відокремлені від domain-моделей (ЛР5, вимога 2)."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.domain.models import Recommendation


class RecommendRequest(BaseModel):
    description: str = Field(
        ..., min_length=1, max_length=500, examples=["ніжний бежевий френч на весілля"]
    )
    length: Literal["short", "medium", "long"] = "medium"
    removal_needed: bool = False
    occasion: Literal["everyday", "work", "party", "wedding"] | None = None


class PriceSchema(BaseModel):
    price_uah: int
    duration_minutes: int
    breakdown: dict[str, int]


class RecommendResponse(BaseModel):
    style: str
    style_title: str
    confidence: float
    price: PriceSchema
    explanation: str
    advice: list[str]
    model_version: str
    processing_ms: int
    request_id: str

    @classmethod
    def from_domain(cls, item: Recommendation) -> "RecommendResponse":
        return cls(
            style=item.style.value,
            style_title=item.style_title,
            confidence=item.confidence,
            price=PriceSchema(
                price_uah=item.price.price_uah,
                duration_minutes=item.price.duration_minutes,
                breakdown=item.price.breakdown,
            ),
            explanation=item.explanation,
            advice=item.advice,
            model_version=item.model_version,
            processing_ms=item.processing_ms,
            request_id=item.request_id,
        )


class StyleItem(BaseModel):
    code: str
    title: str


class StylesResponse(BaseModel):
    """Другий endpoint, що перевикористовує domain-шар (ЛР5)."""

    styles: list[StyleItem]
    model_version: str
