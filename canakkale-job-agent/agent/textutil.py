"""Metin ve URL yardımcıları (Türkçe karakterlere duyarlı)."""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Türkçede "I" -> "ı" ve "İ" -> "i" olur; str.lower() bunu yanlış yapar.
_TR_UPPER_TO_LOWER = str.maketrans({"I": "ı", "İ": "i"})
# Tekilleştirmede "Çanakkale" ile "Canakkale" aynı sayılsın diye ASCII'ye katlama.
_TR_TO_ASCII = str.maketrans(
    {"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u"}
)
_NON_ALNUM = re.compile(r"[^0-9a-z]+")
_WHITESPACE = re.compile(r"\s+")

# URL'den atılacak izleme parametreleri.
_TRACKING_PREFIXES = ("utm_",)
_TRACKING_KEYS = frozenset({"fbclid", "gclid", "ref", "trk", "source"})


def tr_lower(text: str) -> str:
    """Türkçe kurallarına göre küçük harfe çevirir."""
    return text.translate(_TR_UPPER_TO_LOWER).lower()


def clean_whitespace(text: str) -> str:
    """Birden fazla boşluğu teke indirir, baştaki/sondaki boşlukları siler."""
    return _WHITESPACE.sub(" ", text).strip()


def fold_text(text: str | None) -> str:
    """Karşılaştırma için metni sadeleştirir: küçük harf, ASCII, yalnızca harf/rakam."""
    if not text:
        return ""
    folded = tr_lower(text).translate(_TR_TO_ASCII)
    return clean_whitespace(_NON_ALNUM.sub(" ", folded))


def canonicalize_url(url: str) -> str:
    """Aynı ilanın farklı URL biçimlerini tek biçime indirger.

    Alan adını küçük harfe çevirir, #parça kısmını ve izleme parametrelerini atar,
    kalan parametreleri sıralar, sondaki "/" işaretini kaldırır.
    """
    parts = urlsplit(url.strip())
    query = sorted(
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=False)
        if not k.lower().startswith(_TRACKING_PREFIXES) and k.lower() not in _TRACKING_KEYS
    )
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))
