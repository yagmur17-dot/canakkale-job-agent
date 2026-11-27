"""Proje genelinde kullanılan sabit seçenekler.

config.py ve models.py arasındaki döngüsel içe aktarmayı önlemek için ayrı dosyadadır.
"""

from __future__ import annotations

from enum import StrEnum


class LocationTag(StrEnum):
    """İlanın ait olduğu konum. Çanakkale'nin tüm ilçeleri ve uzaktan çalışma."""

    CANAKKALE_MERKEZ = "canakkale_merkez"
    AYVACIK = "ayvacik"
    BAYRAMIC = "bayramic"
    BIGA = "biga"
    BOZCAADA = "bozcaada"
    CAN = "can"
    ECEABAT = "eceabat"
    EZINE = "ezine"
    GELIBOLU = "gelibolu"
    GOKCEADA = "gokceada"
    LAPSEKI = "lapseki"
    YENICE = "yenice"
    UZAKTAN = "uzaktan"
    DIGER = "diger"


class WorkMode(StrEnum):
    """Çalışma şekli."""

    YERINDE = "yerinde"
    UZAKTAN = "uzaktan"
    HIBRIT = "hibrit"
    BILINMIYOR = "bilinmiyor"


class FeedbackType(StrEnum):
    """Kullanıcının Telegram'dan verdiği geri bildirim."""

    BEGENDIM = "begendim"
    GEC = "gec"
    BASVURDUM = "basvurdum"


class ScoreMethod(StrEnum):
    """Puanın nasıl üretildiği."""

    LLM = "llm"
    KURAL = "kural"


class RunStatus(StrEnum):
    """Bir çalışmanın durumu."""

    CALISIYOR = "calisiyor"
    BASARILI = "basarili"
    KISMEN = "kismen"  # Bazı kaynaklar hata verdi ama çalışma tamamlandı.
    HATALI = "hatali"


class RunTrigger(StrEnum):
    """Çalışmayı neyin başlattığı."""

    ZAMANLAYICI = "zamanlayici"
    ELLE = "elle"
    BACKFILL = "backfill"


class LLMProvider(StrEnum):
    """Desteklenen LLM sağlayıcıları."""

    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GEMINI = "gemini"
    OLLAMA = "ollama"
    NONE = "none"
