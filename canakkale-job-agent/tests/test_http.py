from __future__ import annotations

import random

import httpx
import pytest
import respx

from agent.collectors.http import PoliteHttpClient, RobotsDisallowedError
from agent.config import ScrapeSettings

ROBOTS = "User-agent: *\nDisallow: /gizli\n"


class FakeSleep:
    def __init__(self) -> None:
        self.calls: list[float] = []

    async def __call__(self, seconds: float) -> None:
        self.calls.append(seconds)


@pytest.fixture
def settings() -> ScrapeSettings:
    return ScrapeSettings(request_delay_min=3, request_delay_max=10, user_agent="TestAjan/1.0")


@respx.mock
async def test_respects_robots_and_waits(settings: ScrapeSettings) -> None:
    respx.get("https://ornek.com/robots.txt").respond(200, text=ROBOTS)
    ilan = respx.get("https://ornek.com/ilanlar").respond(200, text="ok")
    respx.get("https://ornek.com/gizli/sayfa").respond(200, text="gizli")

    sleep = FakeSleep()
    async with PoliteHttpClient(settings, sleep=sleep, rng=random.Random(1)) as http:
        r1 = await http.get("https://ornek.com/ilanlar")
        r2 = await http.get("https://ornek.com/ilanlar")
        with pytest.raises(RobotsDisallowedError):
            await http.get("https://ornek.com/gizli/sayfa")

    assert r1.text == r2.text == "ok"
    assert ilan.call_count == 2
    # robots.txt + 2 istek -> en az 2 bekleme; her biri 10 sn'den kısa olmalı.
    assert len(sleep.calls) >= 2
    assert all(0 < s <= 10 for s in sleep.calls)
    assert ilan.calls[0].request.headers["User-Agent"] == "TestAjan/1.0"
    assert ilan.calls[0].request.headers["Accept-Language"].startswith("tr-TR")


@respx.mock
async def test_missing_robots_allows_everything(settings: ScrapeSettings) -> None:
    respx.get("https://ornek.com/robots.txt").respond(404)
    respx.get("https://ornek.com/x").respond(200, text="ok")
    async with PoliteHttpClient(settings, sleep=FakeSleep()) as http:
        assert (await http.get("https://ornek.com/x")).text == "ok"


@respx.mock
async def test_unreachable_robots_blocks_site(settings: ScrapeSettings) -> None:
    respx.get("https://ornek.com/robots.txt").mock(side_effect=httpx.ConnectError("yok"))
    async with PoliteHttpClient(settings, sleep=FakeSleep()) as http:
        with pytest.raises(RobotsDisallowedError):
            await http.get("https://ornek.com/x")


@respx.mock
async def test_http_error_raises(settings: ScrapeSettings) -> None:
    respx.get("https://ornek.com/robots.txt").respond(404)
    respx.get("https://ornek.com/x").respond(500)
    async with PoliteHttpClient(settings, sleep=FakeSleep()) as http:
        with pytest.raises(httpx.HTTPStatusError):
            await http.get("https://ornek.com/x")
