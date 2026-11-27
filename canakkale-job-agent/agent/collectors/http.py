"""Kurallara uyan (nazik) HTTP istemcisi.

Kural 5 burada uygulanır:
- Aynı alan adına yapılan istekler arasında rastgele 3–10 sn beklenir.
- robots.txt okunur ve izin verilmeyen adreslere istek atılmaz.
- Gerçekçi bir User-Agent ve Türkçe Accept-Language başlığı gönderilir.
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
from collections.abc import Awaitable, Callable
from types import TracebackType
from typing import Self
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from agent.config import ScrapeSettings

logger = logging.getLogger(__name__)

SleepFunc = Callable[[float], Awaitable[None]]


class RobotsDisallowedError(Exception):
    """robots.txt bu adrese erişime izin vermiyor."""


class PoliteHttpClient:
    """Bekleme süresi ve robots.txt kontrolü olan httpx sarmalayıcısı.

    Kullanım:
        async with PoliteHttpClient(settings.scrape) as http:
            response = await http.get("https://ornek.com/ilanlar")
    """

    def __init__(
        self,
        settings: ScrapeSettings,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: SleepFunc = asyncio.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self._settings = settings
        self._sleep = sleep
        self._rng = rng or random.Random()
        self._client = httpx.AsyncClient(
            headers={
                "User-Agent": settings.user_agent,
                "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.6",
            },
            timeout=settings.request_timeout,
            follow_redirects=True,
            transport=transport,
        )
        self._robots: dict[str, RobotFileParser] = {}
        self._last_request: dict[str, float] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Bağlantıları kapatır."""
        await self._client.aclose()

    async def get(self, url: str, params: dict[str, str] | None = None) -> httpx.Response:
        """robots.txt'e uyarak ve bekleyerek GET isteği atar.

        Raises:
            RobotsDisallowedError: robots.txt erişime izin vermiyorsa.
            httpx.HTTPStatusError: Sunucu 4xx/5xx döndürürse.
        """
        host = urlsplit(url).netloc
        lock = self._locks.setdefault(host, asyncio.Lock())
        async with lock:
            if self._settings.respect_robots and not await self._allowed(url):
                raise RobotsDisallowedError(f"robots.txt izin vermiyor: {url}")
            await self._wait_turn(host)
            try:
                response = await self._client.get(url, params=params)
            finally:
                self._last_request[host] = time.monotonic()
        response.raise_for_status()
        return response

    async def _wait_turn(self, host: str) -> None:
        """Aynı alan adına son istekten bu yana rastgele süre geçmesini bekler."""
        last = self._last_request.get(host)
        if last is None:
            return
        delay = self._rng.uniform(
            self._settings.request_delay_min, self._settings.request_delay_max
        )
        remaining = delay - (time.monotonic() - last)
        if remaining > 0:
            logger.debug("%s için %.1f sn bekleniyor", host, remaining)
            await self._sleep(remaining)

    async def _allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        base = f"{parts.scheme}://{parts.netloc}"
        parser = self._robots.get(base)
        if parser is None:
            parser = await self._fetch_robots(base)
            self._robots[base] = parser
        return parser.can_fetch(self._settings.user_agent, url)

    async def _fetch_robots(self, base: str) -> RobotFileParser:
        parser = RobotFileParser()
        try:
            response = await self._client.get(f"{base}/robots.txt")
        except httpx.HTTPError as exc:
            # robots.txt'e ulaşılamıyorsa temkinli davran: hiçbir şeye izin verme.
            logger.warning("%s/robots.txt okunamadı (%s); site atlanacak", base, exc)
            parser.parse(["User-agent: *", "Disallow: /"])
            return parser
        finally:
            self._last_request[urlsplit(base).netloc] = time.monotonic()

        if response.status_code in (401, 403):
            parser.parse(["User-agent: *", "Disallow: /"])
        elif response.status_code >= 400:
            # robots.txt yoksa (404 vb.) standart gereği her şeye izin verilir.
            parser.parse([])
        else:
            parser.parse(response.text.splitlines())
        return parser
