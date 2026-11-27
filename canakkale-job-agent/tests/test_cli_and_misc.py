from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from agent.brain.llm import LLMClient, build_llm_client
from agent.brain.prompts import load_prompt
from agent.config import LLMSettings, ScheduleSettings
from agent.main import app
from agent.memory.db import make_engine
from agent.memory.profile import Profile, load_profile
from agent.scheduler import JOB_ID, build_scheduler
from tests.conftest import PROJECT_ROOT

runner = CliRunner()


def test_cli_help_lists_commands() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for command in ("run", "serve", "backfill", "stats", "test-notify"):
        assert command in result.output


def test_cli_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "canakkale-job-agent" in result.output


def test_cli_stub_exits_with_error() -> None:
    result = runner.invoke(app, ["run"])
    assert result.exit_code == 1
    assert "henüz uygulanmadı" in result.output


def test_example_profile_is_valid() -> None:
    profile = load_profile(PROJECT_ROOT / "profile.example.yaml")
    assert profile.tum_ilanlar is True


def test_missing_profile_gives_default(tmp_path: Path) -> None:
    assert load_profile(tmp_path / "yok.yaml") == Profile()


def test_prompts_load() -> None:
    text = load_prompt("scoring_system", PROJECT_ROOT / "prompts")
    assert "JSON" in text
    with pytest.raises(ValueError):
        load_prompt("../gizli", PROJECT_ROOT / "prompts")


def test_build_llm_client(monkeypatch: pytest.MonkeyPatch) -> None:
    assert build_llm_client(LLMSettings()) is None
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    client = build_llm_client(LLMSettings())
    assert isinstance(client, LLMClient)
    assert client.model == "llama3.1:8b"


def test_sqlite_engine_creates_folder(tmp_path: Path) -> None:
    engine = make_engine(f"sqlite:///{tmp_path}/alt/agent.db")
    with engine.connect() as conn:
        assert conn.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
    assert (tmp_path / "alt").is_dir()
    engine.dispose()


async def test_scheduler_uses_istanbul() -> None:
    async def noop() -> None:
        return None

    scheduler = build_scheduler(ScheduleSettings(cron="30 8 * * *"), noop)
    job = scheduler.get_job(JOB_ID)
    assert job is not None
    assert str(job.trigger.timezone) == "Europe/Istanbul"
