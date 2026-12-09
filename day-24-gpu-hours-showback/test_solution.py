from datetime import datetime, timezone

import pytest

from solution import gpu_hours_by_team

NOW = datetime(2026, 12, 2, 3, 15, tzinfo=timezone.utc)


def job(job_id, team, gpus, started_at, ended_at):
    return {"job_id": job_id, "team": team, "gpus": gpus,
            "started_at": started_at, "ended_at": ended_at}


def test_sample_mixed_offsets_and_running_job():
    jobs = [
        job("j1", "fraud", 4, "2026-12-01T08:00:00Z", "2026-12-01T10:30:00Z"),
        job("j2", "search", 8, "2026-12-01T09:00:00-08:00", "2026-12-01T18:00:00Z"),
        job("j3", "fraud", 2, "2026-12-02T00:00:00Z", None),
    ]
    assert gpu_hours_by_team(jobs, now=NOW) == [("fraud", 16.5), ("search", 8.0)]


def test_empty_jobs():
    assert gpu_hours_by_team([], now=NOW) == []


def test_ties_sorted_by_team_name():
    jobs = [
        job("a", "vision", 1, "2026-12-01T00:00:00Z", "2026-12-01T02:00:00Z"),
        job("b", "churn", 2, "2026-12-01T00:00:00Z", "2026-12-01T01:00:00Z"),
        job("c", "recs", 3, "2026-12-01T00:00:00Z", "2026-12-01T01:00:00Z"),
    ]
    assert gpu_hours_by_team(jobs, now=NOW) == [
        ("recs", 3.0), ("churn", 2.0), ("vision", 2.0),
    ]


def test_rounds_to_two_decimals_and_zero_length_ok():
    jobs = [
        job("x", "nlp", 1, "2026-12-01T00:00:00+05:30", "2026-12-01T00:20:00+05:30"),
        job("y", "nlp", 4, "2026-12-01T06:00:00Z", "2026-12-01T06:00:00Z"),
    ]
    assert gpu_hours_by_team(jobs, now=NOW) == [("nlp", 0.33)]


def test_end_before_start_raises_with_job_id():
    jobs = [
        job("ok", "fraud", 1, "2026-12-01T00:00:00Z", "2026-12-01T01:00:00Z"),
        # 10:00 Pacific is 18:00 UTC, so this "ends" 2 hours before it starts
        job("bad-42", "fraud", 1, "2026-12-01T10:00:00-08:00", "2026-12-01T16:00:00Z"),
    ]
    with pytest.raises(ValueError, match="bad-42"):
        gpu_hours_by_team(jobs, now=NOW)
