"""`prompts/` klasöründeki .md sistem promptlarını yükler."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=32)
def load_prompt(name: str, prompts_dir: Path = Path("prompts")) -> str:
    """`prompts/<name>.md` dosyasının içeriğini döndürür.

    Raises:
        FileNotFoundError: Dosya yoksa.
    """
    if "/" in name or "\\" in name or name.startswith("."):
        raise ValueError(f"Geçersiz prompt adı: {name!r}")
    path = prompts_dir / f"{name}.md"
    if not path.is_file():
        raise FileNotFoundError(f"Prompt dosyası bulunamadı: {path}")
    return path.read_text(encoding="utf-8").strip()
