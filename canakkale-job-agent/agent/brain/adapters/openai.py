"""OpenAI adaptörü.

Kurulum: `pip install "canakkale-job-agent[openai]"`
"""

from __future__ import annotations

from typing import Any

from pydantic import SecretStr


class OpenAIClient:
    """OpenAI API'si üzerinden `LLMClient` arayüzünü uygular."""

    provider = "openai"

    def __init__(self, *, api_key: SecretStr, model: str, timeout: float) -> None:
        self._api_key = api_key
        self.model = model
        self._timeout = timeout

    async def complete_json(
        self, *, system: str, user: str, schema: dict[str, Any]
    ) -> dict[str, Any]:
        """Şemaya uygun JSON üretilmesini ister ve sözlük olarak döndürür."""
        raise NotImplementedError("OpenAI adaptörü bir sonraki adımlarda uygulanacak.")
