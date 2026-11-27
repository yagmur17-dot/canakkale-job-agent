"""Ollama (yerel model) adaptörü. Ek paket gerektirmez; httpx ile çağrılır."""

from __future__ import annotations

from typing import Any


class OllamaClient:
    """Yerel Ollama sunucusu üzerinden `LLMClient` arayüzünü uygular."""

    provider = "ollama"

    def __init__(self, *, base_url: str, model: str, timeout: float) -> None:
        self._base_url = base_url.rstrip("/")
        self.model = model
        self._timeout = timeout

    async def complete_json(
        self, *, system: str, user: str, schema: dict[str, Any]
    ) -> dict[str, Any]:
        """Şemaya uygun JSON üretilmesini ister ve sözlük olarak döndürür."""
        raise NotImplementedError("Ollama adaptörü bir sonraki adımlarda uygulanacak.")
