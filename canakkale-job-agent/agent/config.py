"""Uygulama ayarları.

Tüm ayarlar ortam değişkenlerinden veya `.env` dosyasından okunur (bkz. `.env.example`).
Gizli değerler `SecretStr` olarak tutulur; loglara ve hata mesajlarına düşmez.
"""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, Self
from zoneinfo import ZoneInfo

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from agent.enums import LLMProvider, LocationTag

# Tüm zamanlar bu saat dilimindedir (kural 6).
TZ = ZoneInfo("Europe/Istanbul")


def now_tr() -> datetime:
    """Şu anki zamanı Europe/Istanbul saat diliminde döndürür."""
    return datetime.now(TZ)


# Model belirtilmezse kullanılacak varsayılanlar. OpenAI ve Gemini için model adı zorunludur.
DEFAULT_MODELS: dict[LLMProvider, str] = {
    LLMProvider.ANTHROPIC: "claude-opus-5-5",
    LLMProvider.OLLAMA: "llama3.1:8b",
}

_ENV_FILE = ".env"


def _config(prefix: str = "") -> SettingsConfigDict:
    return SettingsConfigDict(
        env_prefix=prefix,
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


def _empty_to_none(value: Any) -> Any:
    """`.env` dosyasındaki boş değerleri (ör. `LLM_MODEL=`) None kabul eder."""
    if isinstance(value, str) and not value.strip():
        return None
    return value


class LLMSettings(BaseSettings):
    """LLM sağlayıcı ayarları."""

    model_config = _config("LLM_")

    provider: LLMProvider = LLMProvider.NONE
    model: str | None = None
    max_jobs_per_run: int = Field(default=40, ge=0)
    timeout: float = Field(default=120.0, gt=0)

    anthropic_api_key: SecretStr | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    gemini_api_key: SecretStr | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    ollama_base_url: str = Field(
        default="http://localhost:11434", validation_alias="OLLAMA_BASE_URL"
    )

    _normalize_empty = field_validator(
        "model", "anthropic_api_key", "openai_api_key", "gemini_api_key", mode="before"
    )(_empty_to_none)

    @model_validator(mode="after")
    def _check_provider(self) -> Self:
        required_key = {
            LLMProvider.ANTHROPIC: ("ANTHROPIC_API_KEY", self.anthropic_api_key),
            LLMProvider.OPENAI: ("OPENAI_API_KEY", self.openai_api_key),
            LLMProvider.GEMINI: ("GEMINI_API_KEY", self.gemini_api_key),
        }.get(self.provider)
        if required_key is not None and required_key[1] is None:
            raise ValueError(
                f"LLM_PROVIDER={self.provider.value} seçildi ama {required_key[0]} boş. "
                f"Anahtarı .env dosyasına ekleyin ya da LLM_PROVIDER=none yapın."
            )
        if self.model is None:
            default = DEFAULT_MODELS.get(self.provider)
            if default is None and self.provider is not LLMProvider.NONE:
                raise ValueError(
                    f"LLM_PROVIDER={self.provider.value} için LLM_MODEL belirtilmelidir."
                )
            self.model = default
        return self

    @property
    def enabled(self) -> bool:
        """LLM kullanılacak mı?"""
        return self.provider is not LLMProvider.NONE


class TelegramSettings(BaseSettings):
    """Telegram bot ayarları."""

    model_config = _config("TELEGRAM_")

    bot_token: SecretStr | None = None
    chat_id: str | None = None

    _normalize_empty = field_validator("bot_token", "chat_id", mode="before")(_empty_to_none)

    @property
    def enabled(self) -> bool:
        """Telegram bildirimi için gerekli bilgiler tam mı?"""
        return self.bot_token is not None and self.chat_id is not None


class SmtpSettings(BaseSettings):
    """Yedek bildirim kanalı: e-posta."""

    model_config = _config("SMTP_")

    host: str | None = None
    port: int = Field(default=587, ge=1, le=65535)
    user: str | None = None
    password: SecretStr | None = None
    from_addr: str | None = Field(default=None, validation_alias="SMTP_FROM")
    to_addr: str | None = Field(default=None, validation_alias="SMTP_TO")
    starttls: bool = True

    _normalize_empty = field_validator(
        "host", "user", "password", "from_addr", "to_addr", mode="before"
    )(_empty_to_none)

    @property
    def enabled(self) -> bool:
        """E-posta gönderimi için gerekli bilgiler tam mı?"""
        return all((self.host, self.from_addr, self.to_addr))


class ScrapeSettings(BaseSettings):
    """Kazıma davranışı (kural 5: nazik ve kurallara uygun)."""

    model_config = _config()

    request_delay_min: float = Field(default=3.0, ge=0)
    request_delay_max: float = Field(default=10.0, ge=0)
    request_timeout: float = Field(default=30.0, gt=0)
    respect_robots: bool = True
    user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
    )

    @model_validator(mode="after")
    def _check_delays(self) -> Self:
        if self.request_delay_min > self.request_delay_max:
            raise ValueError(
                "REQUEST_DELAY_MIN, REQUEST_DELAY_MAX değerinden büyük olamaz "
                f"({self.request_delay_min} > {self.request_delay_max})."
            )
        return self


class ScheduleSettings(BaseSettings):
    """`serve` komutunun zamanlaması."""

    model_config = _config("SCHEDULE_")

    cron: str = "30 8,18 * * *"

    @field_validator("cron")
    @classmethod
    def _check_cron(cls, value: str) -> str:
        if len(value.split()) != 5:
            raise ValueError(
                f"SCHEDULE_CRON 5 alanlı bir cron ifadesi olmalı (dakika saat gün ay haftagünü): "
                f"{value!r}"
            )
        return value


class Settings(BaseSettings):
    """Tüm ayarların toplandığı ana sınıf."""

    model_config = _config()

    database_url: str = "sqlite:///data/agent.db"
    log_level: str = "INFO"
    profile_path: Path = Path("profile.yaml")
    prompts_dir: Path = Path("prompts")
    locations: Annotated[list[LocationTag], NoDecode] = Field(
        default_factory=lambda: [
            LocationTag.CANAKKALE_MERKEZ,
            LocationTag.ECEABAT,
            LocationTag.UZAKTAN,
        ]
    )

    llm: LLMSettings = Field(default_factory=LLMSettings)
    telegram: TelegramSettings = Field(default_factory=TelegramSettings)
    smtp: SmtpSettings = Field(default_factory=SmtpSettings)
    scrape: ScrapeSettings = Field(default_factory=ScrapeSettings)
    schedule: ScheduleSettings = Field(default_factory=ScheduleSettings)

    @field_validator("locations", mode="before")
    @classmethod
    def _split_locations(cls, value: Any) -> Any:
        if isinstance(value, str):
            items = [item.strip() for item in value.split(",") if item.strip()]
            if not items:
                raise ValueError("LOCATIONS en az bir konum içermelidir.")
            return items
        return value

    @field_validator("log_level")
    @classmethod
    def _check_log_level(cls, value: str) -> str:
        level = value.upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError(f"Geçersiz LOG_LEVEL: {value!r}")
        return level


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Ayarları bir kez yükler ve önbellekte tutar."""
    return Settings()
