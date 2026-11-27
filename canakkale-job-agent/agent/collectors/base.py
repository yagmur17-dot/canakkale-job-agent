"""Tüm kaynak kollektörlerinin ortak taban sınıfı."""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from typing import Any, ClassVar

from agent.collectors.http import PoliteHttpClient
from agent.models import RawJob, RunSourceStat

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Bir iş ilanı kaynağından ham ilanları toplar.

    Yeni bir kaynak eklemek için:
        1. `agent/collectors/<kaynak>.py` dosyası oluşturun.
        2. Bu sınıftan türeyip `name` ve `collect()` tanımlayın.
        3. Sınıfı `@register` ile işaretleyin (bkz. `registry.py`).
        4. `tests/fixtures/<kaynak>/` altına örnek HTML koyup test yazın.
    """

    #: Benzersiz kaynak adı (veritabanında ve loglarda kullanılır).
    name: ClassVar[str]
    #: Giriş gerektiren kaynaklar kazınmaz (kural 5). True yapılırsa sınıf tanımı hata verir.
    requires_login: ClassVar[bool] = False

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if cls.requires_login:
            raise TypeError(
                f"{cls.__name__}: giriş gerektiren sayfalar kazınamaz (requires_login=True)."
            )

    def __init__(self, http: PoliteHttpClient) -> None:
        self.http = http

    @abstractmethod
    async def collect(self) -> list[RawJob]:
        """Kaynaktaki güncel ilanları döndürür. Hata durumunda istisna fırlatabilir."""

    async def safe_collect(self) -> tuple[list[RawJob], RunSourceStat]:
        """`collect()` metodunu çalıştırır; hata olursa loglar ve boş liste döndürür.

        Kural 2: bir kaynağın çökmesi tüm çalışmayı durdurmamalı.
        """
        start = time.monotonic()
        try:
            jobs = await self.collect()
        except Exception as exc:
            logger.exception("Kaynak '%s' hata verdi", self.name)
            stat = RunSourceStat(
                source=self.name,
                errors=1,
                error_message=f"{type(exc).__name__}: {exc}"[:500],
                duration_s=time.monotonic() - start,
            )
            return [], stat
        stat = RunSourceStat(source=self.name, found=len(jobs), duration_s=time.monotonic() - start)
        logger.info("Kaynak '%s': %d ilan bulundu", self.name, len(jobs))
        return jobs, stat
