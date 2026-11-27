"""Daha önce görülen ilanları ayıklar.

Bir ilan şu durumlarda "görülmüş" sayılır:
- Aynı `canonical_url` veritabanında varsa, ya da
- Aynı `fingerprint` (başlık + şirket + konum) veritabanında varsa.
Aynı çalışmada farklı kaynaklardan gelen kopyalar da tek ilana indirilir.
"""

from __future__ import annotations

from collections.abc import Iterable

from agent.memory.repositories import JobRepository
from agent.models import Job


def dedupe_batch(jobs: Iterable[Job]) -> list[Job]:
    """Aynı çalışma içindeki kopyaları birleştirir (veritabanına bakmadan)."""
    raise NotImplementedError("Toplu tekilleştirme bir sonraki adımda uygulanacak.")


def filter_unseen(jobs: Iterable[Job], repo: JobRepository) -> list[Job]:
    """Veritabanında daha önce kaydedilmiş ilanları çıkarır, yalnızca yenileri döndürür."""
    raise NotImplementedError("Görülmüş ilan filtresi bir sonraki adımda uygulanacak.")
