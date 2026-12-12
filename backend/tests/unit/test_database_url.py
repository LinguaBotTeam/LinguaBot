import pytest
from sqlalchemy.ext.asyncio import create_async_engine

from linguabot.core.config import Settings


@pytest.mark.parametrize("scheme", ["postgresql", "postgres", "postgresql+psycopg"])
def test_neon_url_keeps_credentials_and_tls(monkeypatch, scheme):
    target = "user:p%40ss%2Fx@db.example.org/db?sslmode=require&channel_binding=require"
    monkeypatch.setenv("DATABASE_URL", f"{scheme}://{target}")
    settings = Settings(_env_file=None)
    assert settings.database_url == f"postgresql+psycopg://{target}"
    assert target not in repr(settings)
    engine = create_async_engine(settings.database_url)
    assert engine.dialect.is_async
    assert engine.dialect.driver == "psycopg"
    _, params = engine.dialect.create_connect_args(engine.url)
    assert params["password"] == "p@ss/x"
    assert params["sslmode"] == params["channel_binding"] == "require"


def test_local_sqlite_default(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert Settings(_env_file=None).database_url == "sqlite+aiosqlite:///./linguabot.db"
