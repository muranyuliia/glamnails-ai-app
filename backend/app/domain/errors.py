"""Domain-помилки. Прикладна логіка не знає про HTTPException (ЛР5, вимога 7)."""


class DomainError(Exception):
    code = "domain_error"
    message = "Внутрішня помилка обробки"


class ValidationError(DomainError):
    code = "validation_error"
    message = "Некоректні вхідні дані"

    def __init__(self, message: str | None = None, field: str | None = None):
        self.message = message or self.message
        self.field = field
        super().__init__(self.message)


class AIProviderError(DomainError):
    code = "ai_provider_error"
    message = "AI-компонент тимчасово недоступний"

    def __init__(self, message: str | None = None):
        self.message = message or self.message
        super().__init__(self.message)


class AITimeoutError(AIProviderError):
    code = "ai_timeout"
    message = "AI-компонент не відповів за відведений час"


class NoUsableResultError(DomainError):
    """AI відпрацював, але результат непридатний (ЛР7, сценарій 8)."""

    code = "no_usable_result"
    message = "Не вдалося визначити стиль за цим описом"

    def __init__(self, message: str | None = None, advice: list[str] | None = None):
        self.message = message or self.message
        self.advice = advice or []
        super().__init__(self.message)
