"""Yedek bildirim kanalı: SMTP ile e-posta."""

from __future__ import annotations

from agent.config import SmtpSettings
from agent.models import Job, JobScore, Run


class EmailNotifier:
    """Telegram'a ulaşılamadığında özeti e-posta ile gönderir."""

    name = "email"

    def __init__(self, settings: SmtpSettings) -> None:
        if not settings.enabled:
            raise ValueError("SMTP_HOST, SMTP_FROM ve SMTP_TO ayarlanmalıdır.")
        self._settings = settings

    async def send_digest(self, items: list[tuple[Job, JobScore]], run: Run) -> None:
        """Yeni ilanların özetini e-posta ile gönderir."""
        raise NotImplementedError("E-posta gönderimi ilerleyen adımlarda uygulanacak.")

    async def send_text(self, text: str) -> None:
        """Düz metin e-postası gönderir."""
        raise NotImplementedError("E-posta gönderimi ilerleyen adımlarda uygulanacak.")
