import importlib
import sys


def test_app_imports_with_required_settings(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/research_agent")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("APP_BASE_URL", "http://localhost:8000")
    monkeypatch.setenv("DEFAULT_TIMEZONE", "UTC")

    sys.modules.pop("app.config", None)
    sys.modules.pop("app.main", None)

    app_main = importlib.import_module("app.main")

    assert app_main.app.title == "Research Agent"
    assert any(route.path == "/health" for route in app_main.app.routes)
