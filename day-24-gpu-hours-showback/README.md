# Day 24 — GPU Hours Showback
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Finance wants every ML team to see what share of the shared GPU cluster it burned this month ("showback"). The scheduler exports training jobs with ISO 8601 timestamps, but the jobs come from runners in different regions, so some times are in UTC (`Z`) and some carry a local offset like `-08:00`. A few jobs are still running. You want GPU-hours per team, biggest spender first, without doing any timezone math by hand.

## Task
Implement `gpu_hours_by_team(jobs, *, now)` in `solution.py`.

- `jobs` is a list of dicts with keys `job_id`, `team`, `gpus` (int), `started_at` (str) and `ended_at` (str, or `None` if the job is still running).
- `now` is a timezone-aware `datetime`. A job with `ended_at=None` counts as running until `now`.
- Parse timestamps with `datetime.fromisoformat` (it understands `Z` and offsets like `-08:00`). Aware datetimes in different zones subtract correctly.
- GPU-hours for a job = duration in hours × `gpus`.
- If a job ends **before** it starts, raise `ValueError` with the `job_id` in the message. A zero-length job is fine (0 hours).
- Sum per team, round each total to **2 decimals**, and return a list of `(team, hours)` tuples sorted by hours **descending**, ties broken by team name **ascending**.
- No jobs → `[]`.

### Sample
```python
from datetime import datetime, timezone

jobs = [
    {"job_id": "j1", "team": "fraud", "gpus": 4,
     "started_at": "2026-12-01T08:00:00Z", "ended_at": "2026-12-01T10:30:00Z"},
    {"job_id": "j2", "team": "search", "gpus": 8,
     "started_at": "2026-12-01T09:00:00-08:00", "ended_at": "2026-12-01T18:00:00Z"},
    {"job_id": "j3", "team": "fraud", "gpus": 2,
     "started_at": "2026-12-02T00:00:00Z", "ended_at": None},
]
now = datetime(2026, 12, 2, 3, 15, tzinfo=timezone.utc)

gpu_hours_by_team(jobs, now=now)
# [("fraud", 16.5), ("search", 8.0)]
```
(`j2` started at 09:00 Pacific = 17:00 UTC, so it ran 1 hour on 8 GPUs. `fraud` is 2.5 h × 4 + 3.25 h × 2 = 16.5.)

## Check your work
```bash
pytest -q
```

## JS → Python
In JS, `new Date(a) - new Date(b)` gives milliseconds; in Python, subtracting two `datetime`s gives a `timedelta`, and `.total_seconds()` turns it into a number. `collections.defaultdict(float)` is like `totals[team] = (totals[team] ?? 0) + hours` with the `?? 0` built in.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
