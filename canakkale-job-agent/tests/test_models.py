from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from agent.config import TZ
from agent.enums import ScoreMethod
from agent.models import Job, JobScore, LLMScoreOutput, RawJob, Run, RunSourceStat
from agent.textutil import canonicalize_url, fold_text, tr_lower


def _job(**kwargs: object) -> Job:
    data: dict[str, object] = {
        "source": "test",
        "url": "https://ornek.com/ilan/1",
        "title": "Muhasebe Elemanı",
        "company": "Örnek A.Ş.",
        "location_text": "Çanakkale Merkez",
    }
    data.update(kwargs)
    return Job.model_validate(data)


def test_turkish_lowercase() -> None:
    assert tr_lower("IŞIK İZMİR") == "ışık izmir"
    assert fold_text("  Çanakkale / MERKEZ! ") == "canakkale merkez"


def test_fingerprint_ignores_case_accents_and_punctuation() -> None:
    a = _job()
    b = _job(
        url="https://baska-site.com/x",
        title="  MUHASEBE   ELEMANI ",
        company="ORNEK A.S.",
        location_text="canakkale merkez",
    )
    assert a.fingerprint == b.fingerprint
    assert len(a.fingerprint) == 64


def test_fingerprint_differs_for_different_company() -> None:
    assert _job().fingerprint != _job(company="Başka Ltd.").fingerprint


def test_canonical_url() -> None:
    url = "HTTPS://Ornek.com/ilan/1/?utm_source=x&b=2&a=1#detay"
    assert canonicalize_url(url) == "https://ornek.com/ilan/1?a=1&b=2"
    assert _job(url=url).canonical_url == "https://ornek.com/ilan/1?a=1&b=2"


def test_naive_datetime_is_istanbul() -> None:
    raw = RawJob(
        source="test",
        url="https://ornek.com/1",
        title="Garson",
        posted_at=datetime(2026, 11, 27, 9, 0),
    )
    assert raw.posted_at is not None
    assert raw.posted_at.tzinfo == TZ
    assert raw.posted_at.hour == 9


def test_utc_datetime_converted_to_istanbul() -> None:
    raw = RawJob(
        source="test",
        url="https://ornek.com/1",
        title="Garson",
        posted_at=datetime(2026, 11, 27, 6, 0, tzinfo=UTC),
    )
    assert raw.posted_at is not None
    assert raw.posted_at.hour == 9  # UTC+3


def test_raw_job_rejects_bad_url_and_empty_title() -> None:
    with pytest.raises(ValidationError):
        RawJob(source="test", url="ornek.com/1", title="Garson")
    with pytest.raises(ValidationError):
        RawJob(source="test", url="https://ornek.com/1", title="   ")


def test_llm_output_validation() -> None:
    ok = LLMScoreOutput.model_validate({"score": 80, "summary_tr": "Uygun bir ilan."})
    assert ok.reasons == []
    with pytest.raises(ValidationError):
        LLMScoreOutput.model_validate({"score": 120, "summary_tr": "x"})
    with pytest.raises(ValidationError):
        LLMScoreOutput.model_validate({"score": 50, "summary_tr": "x", "fazla": 1})


def test_llm_schema_has_no_internal_fields() -> None:
    schema = LLMScoreOutput.model_json_schema()
    assert set(schema["properties"]) == {"score", "summary_tr", "reasons", "red_flags"}
    assert schema["additionalProperties"] is False


def test_job_score() -> None:
    score = JobScore(score=50, summary_tr="Özet", method=ScoreMethod.KURAL)
    assert score.scored_at.tzinfo == TZ


def test_run_totals() -> None:
    run = Run(
        sources=[
            RunSourceStat(source="a", found=5, new=2),
            RunSourceStat(source="b", errors=1, error_message="zaman aşımı"),
        ]
    )
    assert run.total_found == 5
    assert run.total_new == 2
    assert [s.ok for s in run.sources] == [True, False]
