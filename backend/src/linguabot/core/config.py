"""Конфигурация приложения, читается из окружения и файла .env."""

from pathlib import Path
from secrets import token_urlsafe

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Корень репозитория: backend/src/linguabot/core/config.py -> parents[4]
_REPO_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "LinguaBot API"
    api_v1_prefix: str = "/api/v1"

    # Каталог со статическим frontend, который раздаёт backend.
    frontend_dir: str = str(_REPO_ROOT / "frontend")

    # SQLite по умолчанию, чтобы проект запускался без внешних сервисов.
    database_url: str = Field(default="sqlite+aiosqlite:///./linguabot.db", repr=False)

    @field_validator("database_url")
    @classmethod
    def select_postgres_driver(cls, value: str) -> str:
        # И API, и Alembic используют create_async_engine. Сохраняем параметры TLS.
        value = value.strip()
        scheme, separator, rest = value.partition("://")
        if separator and scheme in {"postgres", "postgresql"}:
            return f"postgresql+psycopg://{rest}"
        return value

    jwt_secret_key: str = Field(default_factory=lambda: token_urlsafe(48))
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7

    @field_validator("jwt_secret_key")
    @classmethod
    def reject_example_secret(cls, value: str) -> str:
        if not value.strip() or value == "change-me-in-production":
            return token_urlsafe(48)
        return value

    # "*" удобно для локальной разработки. В продакшене укажите конкретные источники.
    cors_origins: list[str] = ["*"]


settings = Settings()
