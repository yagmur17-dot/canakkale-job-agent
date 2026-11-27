"""Bildirim kanallarının ortak arayüzü."""

from __future__ import annotations

from typing import Protocol

from agent.models import Job, JobScore, Run


class NotifyError(Exception):
    """Bildirim gönderilemedi."""


class Notifier(Protocol):
    """Tüm bildirim kanallarının uyduğu arayüz."""

    name: str

    async def send_digest(self, items: list[tuple[Job, JobScore]], run: Run) -> None:
        """Yeni ilanların özetini gönderir.

        Raises:
            NotifyError: Gönderim başarısız olursa (çağıran yedek kanala geçer).
        """
        ...

    async def send_text(self, text: str) -> None:
        """Düz metin mesajı gönderir (test ve hata bildirimleri için)."""
        ...
