"""İlanları puanlar ve Türkçe özet üretir.

Akış (kural 3 ve 4):
1. Yalnızca yeni ve filtreyi geçmiş ilanlar buraya gelir.
2. LLM'den `LLMScoreOutput` şemasına uygun JSON istenir.
3. Yanıt şemaya uymazsa bir kez daha denenir.
4. Yine uymazsa (ya da LLM kapalıysa) `rule_based_score` kullanılır.
"""

from __future__ import annotations

from agent.brain.llm import LLMClient
from agent.memory.preferences import LearnedPreferences
from agent.memory.profile import Profile
from agent.models import Job, JobScore

#: Geçersiz LLM yanıtında en fazla kaç kez yeniden denenecek.
MAX_RETRIES = 1


def rule_based_score(job: Job, profile: Profile, prefs: LearnedPreferences) -> JobScore:
    """LLM olmadan, anahtar kelime ve öğrenilmiş tercihlerle puan hesaplar."""
    raise NotImplementedError("Kural tabanlı puanlama bir sonraki adımlarda uygulanacak.")


async def score_job(
    job: Job,
    *,
    client: LLMClient | None,
    profile: Profile,
    prefs: LearnedPreferences,
) -> JobScore:
    """Tek bir ilanı puanlar; LLM başarısız olursa kural tabanlı puana düşer."""
    raise NotImplementedError("LLM puanlaması bir sonraki adımlarda uygulanacak.")
