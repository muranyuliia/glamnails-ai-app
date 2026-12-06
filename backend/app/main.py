"""Точка входу FastAPI-застосунку GlamNails AI."""
import uuid

from fastapi import FastAPI, Request

from app.api.error_handlers import register_error_handlers
from app.api.routes import health, recommend
from app.core.config import get_settings
from app.core.logging import setup_logging

settings = get_settings()
setup_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Backend service for nail style classification and dynamic pricing in GlamNails AI.",
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Наскрізний request_id у відповіді та логах (ЛР5, розширення)."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


register_error_handlers(app)
app.include_router(health.router)
app.include_router(recommend.router)
