"""Ham ilanları (`RawJob`) ortak biçime (`Job`) dönüştürür.

Görevleri (2. adımda uygulanacak):
- Başlık/şirket/konum metnini temizlemek.
- Konum metninden `LocationTag` listesini çıkarmak (ör. "Merkez/Çanakkale" -> CANAKKALE_MERKEZ).
- Çalışma şeklini (`WorkMode`) belirlemek: "uzaktan", "remote", "hibrit" vb.
"""

from __future__ import annotations

from agent.enums import LocationTag, WorkMode
from agent.models import Job, RawJob


def detect_locations(location_text: str | None, description: str | None) -> list[LocationTag]:
    """Konum metninden ilçe etiketlerini çıkarır."""
    raise NotImplementedError("Konum tespiti bir sonraki adımda uygulanacak.")


def detect_work_mode(raw: RawJob) -> WorkMode:
    """İlanın yerinde / uzaktan / hibrit olduğunu tahmin eder."""
    raise NotImplementedError("Çalışma şekli tespiti bir sonraki adımda uygulanacak.")


def normalize(raw: RawJob) -> Job:
    """Tek bir ham ilanı normalize eder."""
    raise NotImplementedError("Normalize işlemi bir sonraki adımda uygulanacak.")
