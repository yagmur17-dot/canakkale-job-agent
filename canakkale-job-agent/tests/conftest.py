"""Ortak test ayarları."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from agent.config import get_settings

# Testleri etkileyebilecek ortam değişkenleri.
_ENV_PREFIXES = (
    "LLM_",
    "TELEGRAM_",
    "SMTP_",
    "SCHEDULE_",
    "REQUEST_",
    "ANTHROPIC_",
    "OPENAI_",
    "GEMINI_",
    "OLLAMA_",
)
_ENV_KEYS = {
    "DATABASE_URL",
    "LOG_LEVEL",
    "PROFILE_PATH",
    "PROMPTS_DIR",
    "LOCATIONS",
    "RESPECT_ROBOTS",
    "USER_AGENT",
}

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Her testi temiz ortam değişkenleriyle ve .env dosyası olmayan bir klasörde çalıştırır."""
    for key in list(os.environ):
        if key in _ENV_KEYS or key.startswith(_ENV_PREFIXES):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
