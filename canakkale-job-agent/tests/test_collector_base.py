from __future__ import annotations

import pytest

from agent.collectors import BaseCollector, PoliteHttpClient, available_collectors, register
from agent.collectors.registry import _REGISTRY, get_collector
from agent.config import ScrapeSettings
from agent.models import RawJob


class _Basarili(BaseCollector):
    name = "basarili"

    async def collect(self) -> list[RawJob]:
        return [RawJob(source=self.name, url="https://ornek.com/1", title="Kasiyer")]


class _Coken(BaseCollector):
    name = "coken"

    async def collect(self) -> list[RawJob]:
        raise RuntimeError("site değişmiş")


@pytest.fixture
async def http() -> PoliteHttpClient:
    return PoliteHttpClient(ScrapeSettings())


async def test_safe_collect_success(http: PoliteHttpClient) -> None:
    jobs, stat = await _Basarili(http).safe_collect()
    assert len(jobs) == 1
    assert stat.found == 1
    assert stat.ok
    await http.aclose()


async def test_safe_collect_failure_does_not_raise(http: PoliteHttpClient) -> None:
    jobs, stat = await _Coken(http).safe_collect()
    assert jobs == []
    assert not stat.ok
    assert stat.error_message == "RuntimeError: site değişmiş"
    await http.aclose()


def test_login_required_collector_is_rejected() -> None:
    with pytest.raises(TypeError, match="giriş gerektiren"):

        class _Girisli(BaseCollector):  # pyright: ignore[reportUnusedClass]
            name = "girisli"
            requires_login = True

            async def collect(self) -> list[RawJob]:
                return []


def test_registry() -> None:
    register(_Basarili)
    try:
        assert get_collector("basarili") is _Basarili
        assert "basarili" in available_collectors()
        with pytest.raises(ValueError, match="zaten kayıtlı"):
            register(_Basarili)
        with pytest.raises(KeyError, match="Bilinmeyen kaynak"):
            get_collector("yok")
    finally:
        _REGISTRY.pop("basarili", None)
