"""Uzun süre çalışan servis için zamanlayıcı (APScheduler, Europe/Istanbul)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from agent.config import TZ, ScheduleSettings

JOB_ID = "toplama-calismasi"


def build_scheduler(
    settings: ScheduleSettings, job: Callable[[], Awaitable[Any]]
) -> AsyncIOScheduler:
    """Cron ifadesine göre `job` fonksiyonunu çalıştıracak zamanlayıcıyı hazırlar.

    Aynı anda tek çalışma olur (max_instances=1); kaçırılan çalışmalar 1 saate kadar
    telafi edilir, birikmiş çalışmalar tek seferde birleştirilir (coalesce).
    """
    scheduler = AsyncIOScheduler(timezone=TZ)
    scheduler.add_job(
        job,
        CronTrigger.from_crontab(settings.cron, timezone=TZ),
        id=JOB_ID,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )
    return scheduler
