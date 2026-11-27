"""Veritabanı erişim katmanı. Uygulama tablolarla değil, bu depolarla konuşur."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from sqlalchemy.orm import Session

from agent.models import Feedback, Job, JobScore, Run


class JobRepository:
    """İlanların kaydı ve sorgulanması."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def seen_fingerprints(self, fingerprints: Iterable[str]) -> set[str]:
        """Verilen parmak izlerinden veritabanında olanları döndürür."""
        raise NotImplementedError

    def seen_urls(self, canonical_urls: Iterable[str]) -> set[str]:
        """Verilen URL'lerden veritabanında olanları döndürür."""
        raise NotImplementedError

    def add(self, job: Job) -> Job:
        """Yeni ilanı kaydeder ve `id` atanmış hâlini döndürür."""
        raise NotImplementedError

    def get(self, job_id: int) -> Job | None:
        """İlanı kimliğiyle getirir."""
        raise NotImplementedError

    def save_score(self, score: JobScore) -> None:
        """İlanın puanını kaydeder."""
        raise NotImplementedError

    def mark_notified(self, job_ids: Iterable[int], at: datetime) -> None:
        """İlanları "kullanıcıya gösterildi" olarak işaretler."""
        raise NotImplementedError


class FeedbackRepository:
    """Kullanıcı geri bildirimleri."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, feedback: Feedback) -> Feedback:
        """Geri bildirimi kaydeder."""
        raise NotImplementedError

    def list_with_jobs(self, limit: int = 500) -> list[tuple[Feedback, Job]]:
        """Tercih öğrenme için geri bildirimleri ilanlarıyla birlikte döndürür."""
        raise NotImplementedError


class RunRepository:
    """Çalışma kayıtları ve istatistikler."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def start(self, run: Run) -> Run:
        """Yeni çalışmayı kaydeder."""
        raise NotImplementedError

    def finish(self, run: Run) -> None:
        """Çalışmanın sonucunu günceller."""
        raise NotImplementedError

    def recent(self, limit: int = 10) -> list[Run]:
        """Son çalışmaları döndürür."""
        raise NotImplementedError
