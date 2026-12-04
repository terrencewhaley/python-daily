# Day 21 — Alert Dedup
**Phase:** Pythonic idioms + stdlib · **Time:** ~30 min

Your model-serving cluster fires Alertmanager-style alerts into the on-call channel, and when the `fraud-api` latency spikes, the same alert fires every couple of minutes until someone fixes it, so one bad night looks like 40 separate problems. You want to collapse repeated firings into **incidents**, keep the worst severity seen, and list the incidents most-urgent first.

## Task
In `solution.py`, implement:

**1. `Incident`**, a `typing.NamedTuple` with these fields, in this order:
`service: str`, `alertname: str`, `severity: str`, `count: int`, `first: datetime`, `last: datetime`.

**2. `dedupe_alerts(alerts, *, window=timedelta(minutes=10))`** → `list[Incident]`
- `alerts` is a `list` of dicts like `{"service": "fraud-api", "alertname": "HighLatency", "severity": "warning", "fired_at": "2026-12-04T02:00:00+00:00"}`. They are **not** in time order.
- **Skip bad alerts** (don't crash): a missing or empty `service` or `alertname`, a `severity` not in `SEVERITY_RANK` (`"info"` < `"warning"` < `"critical"`), or a `fired_at` that's missing or not a valid ISO 8601 timestamp.
- Group alerts by `(service, alertname)`. Within a group, walk the firings in time order: a firing joins the current incident if it's **at most** `window` after that incident's `last` firing (exactly `window` still joins); otherwise it starts a new incident.
- Each incident's `severity` is the **highest** severity among its firings, `count` is how many firings it holds, and `first`/`last` are its earliest and latest `fired_at` as timezone-aware `datetime`s.
- Return incidents sorted by: severity **highest first**, then `count` **largest first**, then `first` **earliest first**.
- Empty input (or all bad) → `[]`.

### Sample
```python
alerts = [
    {"service": "fraud-api", "alertname": "HighLatency", "severity": "warning",  "fired_at": "2026-12-04T02:00:00+00:00"},
    {"service": "fraud-api", "alertname": "HighLatency", "severity": "critical", "fired_at": "2026-12-04T02:08:00+00:00"},
    {"service": "fraud-api", "alertname": "HighLatency", "severity": "warning",  "fired_at": "2026-12-04T02:05:00+00:00"},
    {"service": "fraud-api", "alertname": "HighLatency", "severity": "warning",  "fired_at": "2026-12-04T03:30:00+00:00"},
    {"service": "feature-store", "alertname": "StaleFeatures", "severity": "warning", "fired_at": "2026-12-04T01:00:00+00:00"},
    {"service": "feature-store", "alertname": "StaleFeatures", "severity": "warning", "fired_at": "2026-12-04T01:10:00+00:00"},
    {"service": "batch-scorer", "alertname": "DiskFull", "severity": "page-me-now", "fired_at": "2026-12-04T01:30:00+00:00"},
]
dedupe_alerts(alerts)
# -> [
#   Incident("fraud-api", "HighLatency", "critical", 3, <02:00 UTC>, <02:08 UTC>),
#   Incident("feature-store", "StaleFeatures", "warning", 2, <01:00 UTC>, <01:10 UTC>),
#   Incident("fraud-api", "HighLatency", "warning", 1, <03:30 UTC>, <03:30 UTC>),
# ]
# (DiskFull is skipped: "page-me-now" isn't a known severity.)
```

## Check your work
```bash
pytest -q
```

## JS → Python
`defaultdict(list)` is the `(groups[key] ??= []).push(x)` pattern built into the dict, and a tuple works as a dict key (unlike a JS array, which `Map` would compare by reference). `sorted(items, key=lambda i: (-rank, -count, first))` replaces a multi-branch `(a, b) => ...` comparator: Python compares the tuples left to right for you.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
