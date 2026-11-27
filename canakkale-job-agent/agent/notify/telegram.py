"""Telegram bildirimi ve geri bildirim düğmeleri (Beğendim / Geç / Başvurdum)."""

from __future__ import annotations

from agent.config import TelegramSettings
from agent.models import Job, JobScore, Run


class TelegramNotifier:
    """İlanları Telegram'a gönderir; her ilanın altına geri bildirim düğmeleri ekler."""

    name = "telegram"

    def __init__(self, settings: TelegramSettings) -> None:
        if not settings.enabled:
            raise ValueError("TELEGRAM_BOT_TOKEN ve TELEGRAM_CHAT_ID ayarlanmalıdır.")
        self._settings = settings

    async def send_digest(self, items: list[tuple[Job, JobScore]], run: Run) -> None:
        """Yeni ilanların özetini gönderir."""
        raise NotImplementedError("Telegram gönderimi ilerleyen adımlarda uygulanacak.")

    async def send_text(self, text: str) -> None:
        """Düz metin mesajı gönderir."""
        raise NotImplementedError("Telegram gönderimi ilerleyen adımlarda uygulanacak.")
