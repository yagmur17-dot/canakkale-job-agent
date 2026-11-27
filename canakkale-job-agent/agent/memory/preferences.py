"""Geri bildirimlerden öğrenilen tercihler.

"Beğendim" ve "Başvurdum" olumlu, "Geç" olumsuz sinyal sayılır. Bu sinyallerden
kelime, şirket, kaynak ve çalışma şekli ağırlıkları çıkarılır; bunlar hem kural
tabanlı puana hem de LLM promptuna (kısa bir tercih özeti olarak) eklenir.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from agent.enums import FeedbackType
from agent.models import Feedback, Job

#: Her geri bildirim türünün ağırlığı.
FEEDBACK_WEIGHTS: dict[FeedbackType, float] = {
    FeedbackType.BASVURDUM: 2.0,
    FeedbackType.BEGENDIM: 1.0,
    FeedbackType.GEC: -1.0,
}


class LearnedPreferences(BaseModel):
    """Öğrenilmiş ağırlıklar. Pozitif değer = daha çok göster."""

    token_weights: dict[str, float] = Field(default_factory=dict)
    company_weights: dict[str, float] = Field(default_factory=dict)
    source_weights: dict[str, float] = Field(default_factory=dict)
    work_mode_weights: dict[str, float] = Field(default_factory=dict)
    sample_size: int = 0

    def summary_tr(self, top_n: int = 8) -> str:
        """LLM promptuna eklenecek kısa Türkçe tercih özeti."""
        raise NotImplementedError


def learn_preferences(history: list[tuple[Feedback, Job]]) -> LearnedPreferences:
    """Geri bildirim geçmişinden tercihleri hesaplar."""
    raise NotImplementedError("Tercih öğrenme ilerleyen adımlarda uygulanacak.")
