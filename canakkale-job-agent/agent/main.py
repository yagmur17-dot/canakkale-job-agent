"""Komut satırı arayüzü.

Örnekler:
    python -m agent run            # Bir kez çalış (cron / GitHub Actions için)
    python -m agent serve          # Zamanlayıcıyla sürekli çalış
    python -m agent backfill --gun 7
    python -m agent stats
    python -m agent test-notify
"""

from __future__ import annotations

import logging
from enum import StrEnum
from typing import Annotated

import typer

from agent import __version__

app = typer.Typer(
    name="canakkale-job-agent",
    help="Çanakkale ve uzaktan iş ilanlarını toplayıp Telegram'dan gönderen ajan.",
    no_args_is_help=True,
    add_completion=False,
)


class Channel(StrEnum):
    """Test mesajı gönderilecek kanal."""

    telegram = "telegram"
    email = "email"


def _setup_logging(level: str) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _not_implemented(command: str, step: str) -> None:
    typer.secho(f"'{command}' komutu henüz uygulanmadı ({step}).", fg=typer.colors.YELLOW, err=True)
    raise typer.Exit(code=1)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"canakkale-job-agent {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option("--version", callback=_version_callback, is_eager=True, help="Sürümü göster."),
    ] = False,
    log_level: Annotated[
        str, typer.Option("--log-level", help="DEBUG, INFO, WARNING, ERROR")
    ] = "INFO",
) -> None:
    """Çanakkale iş ilanı ajanı."""
    _setup_logging(log_level.upper())


@app.command()
def run(
    kaynak: Annotated[
        list[str] | None,
        typer.Option("--kaynak", "-k", help="Yalnızca bu kaynak(lar)ı çalıştır."),
    ] = None,
    deneme: Annotated[
        bool, typer.Option("--deneme", help="Bildirim gönderme, veritabanına yazma.")
    ] = False,
) -> None:
    """İlanları bir kez topla, puanla ve yenileri gönder."""
    _not_implemented("run", "kollektör ve pipeline adımlarında")


@app.command()
def serve() -> None:
    """Zamanlayıcıyla sürekli çalış (SCHEDULE_CRON) ve Telegram düğmelerini dinle."""
    _not_implemented("serve", "zamanlayıcı adımında")


@app.command()
def backfill(
    gun: Annotated[int, typer.Option("--gun", min=1, max=60, help="Kaç gün geriye gidilsin.")] = 7,
) -> None:
    """Geçmiş ilanları bildirim göndermeden veritabanına doldur."""
    _not_implemented("backfill", "kollektör adımında")


@app.command()
def stats() -> None:
    """Son çalışmaların ve geri bildirimlerin istatistiklerini göster."""
    _not_implemented("stats", "veritabanı adımında")


@app.command("test-notify")
def test_notify(
    kanal: Annotated[Channel, typer.Option("--kanal", help="Hangi kanal denensin.")] = (
        Channel.telegram
    ),
) -> None:
    """Bildirim kanalına deneme mesajı gönder."""
    _not_implemented("test-notify", "bildirim adımında")


if __name__ == "__main__":
    app()
