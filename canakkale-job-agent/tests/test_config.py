from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from agent.config import TZ, LLMSettings, ScrapeSettings, Settings, now_tr
from agent.enums import LLMProvider, LocationTag


def test_defaults_without_env_file() -> None:
    settings = Settings()
    assert settings.database_url == "sqlite:///data/agent.db"
    assert settings.llm.provider is LLMProvider.NONE
    assert settings.llm.enabled is False
    assert settings.telegram.enabled is False
    assert settings.smtp.enabled is False
    assert settings.scrape.request_delay_min == 3
    assert settings.scrape.request_delay_max == 10
    assert settings.locations == [
        LocationTag.CANAKKALE_MERKEZ,
        LocationTag.ECEABAT,
        LocationTag.UZAKTAN,
    ]


def test_reads_env_file(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text(
        "LOCATIONS=biga, gelibolu\nTELEGRAM_BOT_TOKEN=abc\nTELEGRAM_CHAT_ID=42\nLLM_MODEL=\n",
        encoding="utf-8",
    )
    settings = Settings()
    assert settings.locations == [LocationTag.BIGA, LocationTag.GELIBOLU]
    assert settings.telegram.enabled is True
    assert settings.telegram.bot_token is not None
    assert settings.telegram.bot_token.get_secret_value() == "abc"
    # Gizli değer metin gösteriminde açığa çıkmamalı.
    assert "abc" not in repr(settings.telegram)


def test_invalid_location_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOCATIONS", "istanbul")
    with pytest.raises(ValidationError):
        Settings()


def test_delay_min_greater_than_max(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REQUEST_DELAY_MIN", "12")
    with pytest.raises(ValidationError, match="REQUEST_DELAY_MIN"):
        ScrapeSettings()


def test_provider_without_key_gives_turkish_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    with pytest.raises(ValidationError, match="ANTHROPIC_API_KEY boş"):
        LLMSettings()


def test_provider_default_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    assert LLMSettings().model == "claude-opus-5-5"


def test_openai_requires_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    with pytest.raises(ValidationError, match="LLM_MODEL"):
        LLMSettings()


def test_invalid_cron(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SCHEDULE_CRON", "her gün")
    with pytest.raises(ValidationError, match="SCHEDULE_CRON"):
        Settings()


def test_now_tr_is_istanbul() -> None:
    assert now_tr().tzinfo == TZ
