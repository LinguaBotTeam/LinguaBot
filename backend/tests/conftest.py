"""Общие настройки тестов: отдельная база и клиент приложения."""

import os
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_linguabot.db")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-with-at-least-32-bytes!")

# create_all не меняет уже существующие таблицы, поэтому старый файл тестовой
# базы (до изменения схемы) удаляется перед запуском набора.
_TEST_DATABASE = Path(__file__).resolve().parents[1] / "test_linguabot.db"
if "test_linguabot.db" in os.environ["DATABASE_URL"] and _TEST_DATABASE.exists():
    _TEST_DATABASE.unlink()

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from linguabot.main import app  # noqa: E402


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client
