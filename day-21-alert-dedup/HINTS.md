# Hints (smallest nudge first)

1. Do it in two passes. First, clean and group: `groups = defaultdict(list)`, and for each good alert append `(fired_at_datetime, severity)` to `groups[(service, alertname)]`. `datetime.fromisoformat(...)` raises `ValueError` on a bad string (and `TypeError` on `None`), so wrap just that call in `try` / `except` and `continue`. Second, sort each group's list and walk it.

2. While walking a sorted group, keep the "current incident" as a few local variables (`first`, `last`, `count`, `sev`). If `ts - last <= window`, update them (`max(sev, new_sev, key=SEVERITY_RANK.get)` picks the worse severity); otherwise append an `Incident(...)` for the old one and start fresh. Don't forget to append the last open incident after the loop. Finish with `sorted(incidents, key=lambda i: (-SEVERITY_RANK[i.severity], -i.count, i.first))`.
