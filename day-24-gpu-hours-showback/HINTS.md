# Hints (smallest nudge first)

1. Don't touch the strings: `datetime.fromisoformat("2026-12-01T09:00:00-08:00")` already knows its timezone, and `end - start` between two aware datetimes is a `timedelta` that accounts for the offsets. `delta.total_seconds() / 3600` is hours.

2. Make `totals = defaultdict(float)`, then for each job: `start = fromisoformat(...)`, `end = now if job["ended_at"] is None else fromisoformat(...)`, raise `ValueError(f"... {job['job_id']} ...")` if `end < start`, and add `hours * job["gpus"]` to `totals[job["team"]]`. At the end, `sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))` gives biggest first with names A→Z on ties; round inside a comprehension.
