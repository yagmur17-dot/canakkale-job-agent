"""Kullanıcıya giden Türkçe mesajların biçimlendirilmesi.

Telegram mesajları HTML kipinde gönderilir; mesaj başına 4096 karakter sınırı vardır.
"""

from __future__ import annotations

import html

from agent.models import Job, JobScore, Run

#: Telegram'ın tek mesaj için karakter sınırı.
TELEGRAM_MAX_CHARS = 4096


def escape(text: str) -> str:
    """Telegram HTML kipi için metni güvenli hâle getirir."""
    return html.escape(text, quote=False)


def format_job(job: Job, score: JobScore) -> str:
    """Tek bir ilanı Telegram mesajı olarak biçimlendirir."""
    raise NotImplementedError("Mesaj biçimi Telegram adımında uygulanacak.")


def format_run_summary(run: Run) -> str:
    """Çalışma özetini (kaç ilan, hangi kaynak hata verdi) biçimlendirir."""
    raise NotImplementedError("Mesaj biçimi Telegram adımında uygulanacak.")
