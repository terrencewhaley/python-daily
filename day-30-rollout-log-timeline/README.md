# Day 30 — Rollout Log Timeline

**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Last night's `fraud-v4` rollout was rolled back, and the postmortem needs a timeline of which model version was serving when. Each replica of the model server wrote its own log, already in time order, but the files are far too big to load and sort together. You want to merge them **lazily** into one ordered stream, then squash that stream into one row per stretch of the same version. Two stdlib tools do the heavy lifting: `heapq.merge` and `itertools.groupby`.

## Task

Implement two functions in `solution.py`. Every log line looks like this, with fields separated by single spaces:

```
<timestamp> <replica> <version> <status>
2026-12-16T02:00:01Z pod-b fraud-v3 200
```

All timestamps use this exact UTC format, so comparing them as plain strings gives the right time order. No `datetime` needed.

**`merge_logs(*sources)`** → yields `str`

- Each source is an iterable of lines (a list, an open file, a generator), already sorted by timestamp.
- Yield every line from all sources in timestamp order, with surrounding whitespace (like the trailing `\n`) stripped. Skip blank lines.
- Order by **timestamp only**. If two lines have the same timestamp, the one from the earlier source argument comes first.
- Stay lazy: don't read a whole source into a list or call `sorted()`. One test passes in a log that never ends.
- No sources → yields nothing.

**`version_timeline(lines)`** → `list[tuple[str, str, str, int]]`

- `lines` is any iterable of clean, ordered lines, such as the output of `merge_logs`. You can only loop over it once.
- Return one `(version, first_timestamp, last_timestamp, request_count)` tuple for each **consecutive run** of the same version, in order.
- If a version comes back later (a rollback!), it gets a **new** tuple. Don't combine it with the earlier one.
- No lines → `[]`.

### Sample

```python
pod_a = [
    "2026-12-16T02:00:00Z pod-a fraud-v3 200\n",
    "2026-12-16T02:00:05Z pod-a fraud-v4 500\n",
    "2026-12-16T02:00:09Z pod-a fraud-v3 200\n",
]
pod_b = [
    "2026-12-16T02:00:01Z pod-b fraud-v3 200\n",
    "2026-12-16T02:00:06Z pod-b fraud-v4 500\n",
    "2026-12-16T02:00:07Z pod-b fraud-v4 200\n",
]

version_timeline(merge_logs(pod_a, pod_b))
# [("fraud-v3", "2026-12-16T02:00:00Z", "2026-12-16T02:00:01Z", 2),
#  ("fraud-v4", "2026-12-16T02:00:05Z", "2026-12-16T02:00:07Z", 3),
#  ("fraud-v3", "2026-12-16T02:00:09Z", "2026-12-16T02:00:09Z", 1)]
```

## Check your work

```bash
pytest -q
```

## JS → Python

`itertools.groupby` is **not** JavaScript's `Object.groupBy`. The JS one collects every match into one bucket per key, while Python's only groups neighbors and starts a new group each time the key changes, like `uniq` in the shell. Today that's exactly what you want.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
