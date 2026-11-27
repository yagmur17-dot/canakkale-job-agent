"""Uygulamanın veri modelleri (pydantic v2).

Veritabanı tabloları `agent/memory/tables.py` içindedir; bu dosyadaki modeller
katmanlar arasında taşınan, doğrulanmış verileri temsil eder.
"""

from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from agent.config import TZ, now_tr
from agent.enums import (
    FeedbackType,
    LocationTag,
    RunStatus,
    RunTrigger,
    ScoreMethod,
    WorkMode,
)
from agent.textutil import canonicalize_url, clean_whitespace, fold_text

# Ortak tipler ---------------------------------------------------------------


def _to_istanbul(value: datetime) -> datetime:
    """Saat dilimi olmayan zamanı İstanbul kabul eder, olanı İstanbul'a çevirir."""
    if value.tzinfo is None:
        return value.replace(tzinfo=TZ)
    return value.astimezone(TZ)


TrDatetime = Annotated[datetime, AfterValidator(_to_istanbul)]
"""Her zaman Europe/Istanbul saat dilimine sahip datetime."""


def _check_http_url(value: str) -> str:
    value = value.strip()
    if not value.lower().startswith(("http://", "https://")):
        raise ValueError(f"Geçersiz URL (http/https ile başlamalı): {value!r}")
    return value


HttpUrlStr = Annotated[str, AfterValidator(_check_http_url)]


def compute_fingerprint(title: str, company: str | None, location: str | None) -> str:
    """İlanın kaynaktan bağımsız parmak izi.

    Aynı ilan farklı sitelerde ya da farklı yazımlarla çıkarsa (büyük/küçük harf,
    Türkçe karakter, noktalama) aynı parmak izini üretir.
    """
    key = "|".join(fold_text(part) for part in (title, company, location))
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


# İlanlar --------------------------------------------------------------------


class RawJob(BaseModel):
    """Bir kollektörün kaynaktan çektiği, henüz işlenmemiş ilan."""

    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    source: str = Field(min_length=1, description="Kaynak adı, ör. 'iskur'")
    url: HttpUrlStr
    title: str = Field(min_length=1)
    company: str | None = None
    location_text: str | None = None
    description: str | None = None
    salary_text: str | None = None
    posted_at: TrDatetime | None = None
    collected_at: TrDatetime = Field(default_factory=now_tr)
    extra: dict[str, str] = Field(default_factory=dict, description="Kaynağa özgü ek alanlar")


class Job(BaseModel):
    """Normalize edilmiş, tekilleştirmeye hazır ilan."""

    model_config = ConfigDict(str_strip_whitespace=True)

    id: int | None = None
    source: str
    url: HttpUrlStr
    canonical_url: str = ""
    title: str = Field(min_length=1)
    company: str | None = None
    location_text: str | None = None
    locations: list[LocationTag] = Field(default_factory=list)
    work_mode: WorkMode = WorkMode.BILINMIYOR
    description: str | None = None
    salary_text: str | None = None
    posted_at: TrDatetime | None = None
    first_seen_at: TrDatetime = Field(default_factory=now_tr)
    last_seen_at: TrDatetime = Field(default_factory=now_tr)
    fingerprint: str = ""

    @field_validator("title")
    @classmethod
    def _clean_title(cls, value: str) -> str:
        return clean_whitespace(value)

    def model_post_init(self, context: Any, /) -> None:
        """Boş bırakılan türetilmiş alanları doldurur."""
        if not self.canonical_url:
            self.canonical_url = canonicalize_url(self.url)
        if not self.fingerprint:
            self.fingerprint = compute_fingerprint(self.title, self.company, self.location_text)


# Puanlama -------------------------------------------------------------------


class LLMScoreOutput(BaseModel):
    """LLM'den beklenen JSON çıktısının şeması (kural 4: her zaman doğrulanır)."""

    model_config = ConfigDict(extra="forbid")

    score: int = Field(ge=0, le=100, description="0-100 arası uygunluk puanı")
    summary_tr: str = Field(min_length=1, max_length=600, description="Türkçe kısa özet")
    reasons: list[str] = Field(default_factory=list, max_length=5)
    red_flags: list[str] = Field(default_factory=list, max_length=5)


class JobScore(LLMScoreOutput):
    """Bir ilana verilmiş, kaydedilmeye hazır puan."""

    job_id: int | None = None
    method: ScoreMethod
    model_name: str | None = None
    scored_at: TrDatetime = Field(default_factory=now_tr)


# Geri bildirim --------------------------------------------------------------


class Feedback(BaseModel):
    """Kullanıcının bir ilan hakkındaki geri bildirimi."""

    id: int | None = None
    job_id: int
    type: FeedbackType
    note: str | None = None
    created_at: TrDatetime = Field(default_factory=now_tr)


# Çalışmalar -----------------------------------------------------------------


class RunSourceStat(BaseModel):
    """Bir çalışmada tek bir kaynağın sonucu."""

    source: str
    found: int = Field(default=0, ge=0)
    new: int = Field(default=0, ge=0)
    errors: int = Field(default=0, ge=0)
    error_message: str | None = None
    duration_s: float = Field(default=0.0, ge=0)

    @property
    def ok(self) -> bool:
        """Kaynak hatasız tamamlandı mı?"""
        return self.errors == 0


class Run(BaseModel):
    """Bir toplama-puanlama-bildirim çalışması."""

    id: int | None = None
    trigger: RunTrigger = RunTrigger.ELLE
    status: RunStatus = RunStatus.CALISIYOR
    started_at: TrDatetime = Field(default_factory=now_tr)
    finished_at: TrDatetime | None = None
    sources: list[RunSourceStat] = Field(default_factory=list)
    llm_calls: int = Field(default=0, ge=0)
    notified_count: int = Field(default=0, ge=0)

    @property
    def total_found(self) -> int:
        """Tüm kaynaklarda bulunan ilan sayısı."""
        return sum(s.found for s in self.sources)

    @property
    def total_new(self) -> int:
        """Tüm kaynaklardaki yeni ilan sayısı."""
        return sum(s.new for s in self.sources)
