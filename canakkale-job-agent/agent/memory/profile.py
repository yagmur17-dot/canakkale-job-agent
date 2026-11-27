"""Kullanıcının arama profili (`profile.yaml`)."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field


class Profile(BaseModel):
    """Ne tür ilanların istendiğini tanımlar.

    `tum_ilanlar: true` iken konumu uyan tüm ilanlar gönderilir; anahtar kelimeler
    ve geri bildirimler yalnızca sıralamayı etkiler, ilan elemez.
    """

    model_config = ConfigDict(extra="forbid")

    tum_ilanlar: bool = True
    ilgi_alanlari: list[str] = Field(default_factory=list)
    olumlu_anahtar_kelimeler: list[str] = Field(default_factory=list)
    haric_anahtar_kelimeler: list[str] = Field(default_factory=list)
    haric_sirketler: list[str] = Field(default_factory=list)
    notlar: str = ""


def load_profile(path: Path) -> Profile:
    """Profili YAML dosyasından okur. Dosya yoksa varsayılan profil döner."""
    if not path.is_file():
        return Profile()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} geçerli bir profil değil (anahtar: değer biçiminde olmalı).")
    return Profile.model_validate(data)
