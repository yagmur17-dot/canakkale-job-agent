"""Kollektör kaydı: hangi kaynakların çalıştırılacağını belirler."""

from __future__ import annotations

from typing import TypeVar

from agent.collectors.base import BaseCollector

C = TypeVar("C", bound=type[BaseCollector])

_REGISTRY: dict[str, type[BaseCollector]] = {}


def register(cls: C) -> C:
    """Kollektör sınıfını kayda ekleyen dekoratör."""
    if cls.name in _REGISTRY:
        raise ValueError(f"'{cls.name}' adlı kollektör zaten kayıtlı.")
    _REGISTRY[cls.name] = cls
    return cls


def available_collectors() -> dict[str, type[BaseCollector]]:
    """Kayıtlı tüm kollektörleri döndürür."""
    return dict(_REGISTRY)


def get_collector(name: str) -> type[BaseCollector]:
    """Ada göre kollektör sınıfını döndürür."""
    try:
        return _REGISTRY[name]
    except KeyError as exc:
        known = ", ".join(sorted(_REGISTRY)) or "(henüz yok)"
        raise KeyError(f"Bilinmeyen kaynak: {name!r}. Kayıtlı kaynaklar: {known}") from exc
