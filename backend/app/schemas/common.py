from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Єдиний формат помилки. Stack trace користувачу не показується."""

    code: str
    message: str
    field: str | None = None
    advice: list[str] = []
    request_id: str | None = None


class HealthResponse(BaseModel):
    status: str
    app_version: str
    model_version: str
    provider: str
    ai_ready: bool
