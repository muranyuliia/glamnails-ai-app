"""Централізована конфігурація застосунку (ЛР5, вимога 8).

Усі параметри читаються з environment variables, значення за замовчуванням
придатні для локального запуску. Секрети в коді не зберігаються.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="GLAMNAILS_", extra="ignore")

    app_name: str = "GlamNails AI Backend"
    app_version: str = "2.0.0"

    # Який provider використовувати: "ml" (реальний) або "mock" (детермінований)
    style_provider: str = "ml"
    # Версія AI-компонента: "v1" (базова, ЛР2) або "v2" (розширена, ЛР6)
    model_version: str = "v2"
    # Поріг впевненості для v2: нижче -> стиль "невизначено" (ЛР6)
    confidence_threshold: float = 0.45
    # Обмеження часу очікування AI-провайдера, секунди (ЛР5, розширення)
    provider_timeout_seconds: float = 5.0
    # Вмикає fallback-provider при збої основного (ЛР5, розширення)
    enable_fallback: bool = True

    models_dir: Path = BASE_DIR / "ml" / "artifacts"
    data_dir: Path = BASE_DIR / "ml" / "data"

    log_level: str = "INFO"

    @property
    def model_path_v1(self) -> Path:
        return self.models_dir / "style_clf_v1.joblib"

    @property
    def model_path_v2(self) -> Path:
        return self.models_dir / "style_clf_v2.joblib"


@lru_cache
def get_settings() -> Settings:
    return Settings()
