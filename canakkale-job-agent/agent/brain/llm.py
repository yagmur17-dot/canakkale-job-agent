"""Sağlayıcıdan bağımsız LLM arayüzü.

Uygulamanın geri kalanı yalnızca `LLMClient` arayüzünü bilir; hangi sağlayıcının
kullanılacağı `.env` dosyasındaki `LLM_PROVIDER` ile seçilir.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from agent.config import LLMSettings
from agent.enums import LLMProvider


class LLMError(Exception):
    """LLM çağrısı başarısız oldu (ağ, kota, geçersiz yanıt vb.)."""


@runtime_checkable
class LLMClient(Protocol):
    """Tüm LLM adaptörlerinin uyduğu arayüz."""

    provider: str
    model: str

    async def complete_json(
        self, *, system: str, user: str, schema: dict[str, Any]
    ) -> dict[str, Any]:
        """Verilen JSON şemasına uygun bir yanıt üretir.

        Doğrulama burada değil, çağıran tarafta (scoring.py) yapılır; böylece
        geçersiz yanıtta yeniden deneme ve kural tabanlı puana düşme tek yerde kalır.

        Raises:
            LLMError: İstek başarısız olursa.
        """
        ...


def build_llm_client(settings: LLMSettings) -> LLMClient | None:
    """Ayarlara göre uygun adaptörü oluşturur. `LLM_PROVIDER=none` ise None döner."""
    provider = settings.provider
    if provider is LLMProvider.NONE:
        return None
    model = settings.model
    assert model is not None  # LLMSettings doğrulaması bunu garanti eder.

    if provider is LLMProvider.ANTHROPIC:
        from agent.brain.adapters.anthropic import AnthropicClient

        assert settings.anthropic_api_key is not None
        return AnthropicClient(
            api_key=settings.anthropic_api_key, model=model, timeout=settings.timeout
        )
    if provider is LLMProvider.OPENAI:
        from agent.brain.adapters.openai import OpenAIClient

        assert settings.openai_api_key is not None
        return OpenAIClient(api_key=settings.openai_api_key, model=model, timeout=settings.timeout)
    if provider is LLMProvider.GEMINI:
        from agent.brain.adapters.gemini import GeminiClient

        assert settings.gemini_api_key is not None
        return GeminiClient(api_key=settings.gemini_api_key, model=model, timeout=settings.timeout)
    if provider is LLMProvider.OLLAMA:
        from agent.brain.adapters.ollama import OllamaClient

        return OllamaClient(
            base_url=settings.ollama_base_url, model=model, timeout=settings.timeout
        )
    raise ValueError(f"Desteklenmeyen LLM sağlayıcısı: {provider}")
