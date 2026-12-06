"""Централізоване перетворення domain-помилок на HTTP-відповіді (ЛР5, вимога 7)."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.domain.errors import (
    AIProviderError,
    AITimeoutError,
    DomainError,
    NoUsableResultError,
    ValidationError,
)

logger = get_logger(__name__)

STATUS_BY_CODE = {
    "validation_error": 422,
    "no_usable_result": 422,
    "ai_provider_error": 503,
    "ai_timeout": 504,
    "domain_error": 500,
}


def _payload(code: str, message: str, request: Request, **extra) -> dict:
    data = {
        "code": code,
        "message": message,
        "request_id": getattr(request.state, "request_id", None),
    }
    data.update(extra)
    return data


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ValidationError)
    async def _validation(request: Request, exc: ValidationError):
        return JSONResponse(
            status_code=422,
            content=_payload(exc.code, exc.message, request, field=exc.field),
        )

    @app.exception_handler(NoUsableResultError)
    async def _no_result(request: Request, exc: NoUsableResultError):
        return JSONResponse(
            status_code=422,
            content=_payload(exc.code, exc.message, request, advice=exc.advice),
        )

    @app.exception_handler(AITimeoutError)
    async def _timeout(request: Request, exc: AITimeoutError):
        return JSONResponse(
            status_code=504, content=_payload(exc.code, exc.message, request)
        )

    @app.exception_handler(AIProviderError)
    async def _provider(request: Request, exc: AIProviderError):
        return JSONResponse(
            status_code=503, content=_payload(exc.code, exc.message, request)
        )

    @app.exception_handler(DomainError)
    async def _domain(request: Request, exc: DomainError):
        return JSONResponse(
            status_code=STATUS_BY_CODE.get(exc.code, 500),
            content=_payload(exc.code, exc.message, request),
        )

    @app.exception_handler(RequestValidationError)
    async def _pydantic(request: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        field = ".".join(str(p) for p in first.get("loc", [])[1:]) or None
        return JSONResponse(
            status_code=422,
            content=_payload(
                "validation_error",
                "Некоректні вхідні дані запиту",
                request,
                field=field,
            ),
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception):
        logger.exception("Необроблена помилка: %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content=_payload("internal_error", "Внутрішня помилка сервера", request),
        )
