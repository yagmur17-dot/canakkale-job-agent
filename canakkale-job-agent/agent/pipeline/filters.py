"""Kural tabanlı filtreler. LLM'den ÖNCE çalışır (kural 3: maliyet kontrolü).

Varsayılan profilde (`tum_ilanlar: true`) Çanakkale'deki tüm ilanlar geçer;
yalnızca konum dışı ve açıkça istenmeyen ilanlar elenir.
"""

from __future__ import annotations

from dataclasses import dataclass

from agent.memory.profile import Profile
from agent.models import Job


@dataclass(frozen=True, slots=True)
class FilterResult:
    """Filtre kararı ve gerekçesi (loglama ve istatistik için)."""

    passed: bool
    reason: str = ""


def apply_filters(job: Job, profile: Profile) -> FilterResult:
    """İlanın profile uyup uymadığına karar verir."""
    raise NotImplementedError("Filtreler bir sonraki adımda uygulanacak.")
