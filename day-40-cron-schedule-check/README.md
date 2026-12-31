# Day 40 — Cron Schedule Check

**Phase:** Scripts and tooling · **Time:** ~30 min

Your team moved the nightly fraud-model retrain from a crontab on the scheduler boxes into a small Python orchestrator, but the schedules are still written as cron expressions like `30 2 * * 1-5`. Last week someone set `0 2 * * 6-7` thinking it meant "weekends at 2am", and nobody could say when it would actually fire until it did. Write the piece the orchestrator (and a `--dry-run` flag) needs: parse a cron expression, check whether it matches a given minute, and work out the next time it fires.

## Task

A cron expression has **five** fields separated by whitespace:

| Field        | Allowed values                      |
|--------------|-------------------------------------|
| minute       | 0–59                                |
| hour         | 0–23                                |
| day of month | 1–31                                |
| month        | 1–12                                |
| day of week  | 0–7 (0 **and** 7 both mean Sunday)  |

Implement three functions in `solution.py`.

**`parse_field(text, lo, hi)`** → `set[int]`
- A field is a comma-separated list of parts. Each part is one of:
  - `*` → every value from `lo` to `hi`
  - `N` → just `N`
  - `A-B` → `A` through `B`, inclusive
  - any of the above followed by `/S` → every `S`-th value of that range, starting at its first value (`*/15` → 0, 15, 30, 45; `10-20/5` → 10, 15, 20)
- Return the union of all parts as a set.
- Raise `ValueError` for anything else: empty text or an empty part, non-numbers, a value outside `lo..hi`, a range with `A > B`, or a step that isn't a positive integer.

**`cron_matches(expr, when)`** → `bool`
- Raise `ValueError` if `expr` doesn't have exactly five fields, or any field is invalid.
- Return `True` if `when` (a `datetime`) matches **all five** fields. Seconds and microseconds are ignored.
- Careful: cron counts the week from **Sunday = 0**, but Python's `datetime.weekday()` says **Monday = 0**.
- (Real cron has a quirk where day-of-month and day-of-week are OR-ed together when both are restricted. Skip it: all five fields must match.)

**`next_run(expr, after)`** → `datetime`
- Return the first whole minute **strictly after** `after` (seconds and microseconds set to 0) that `cron_matches`.
- If nothing matches within 366 days of `after`, raise `ValueError` (for example, `0 0 31 2 *`: there is no February 31st).

### Sample

```python
from datetime import datetime

parse_field("*/15", 0, 59)        # {0, 15, 30, 45}
parse_field("1-5,0", 0, 7)        # {0, 1, 2, 3, 4, 5}
parse_field("61", 0, 59)          # ValueError

# weekdays at 02:30
cron_matches("30 2 * * 1-5", datetime(2026, 1, 5, 2, 30))   # True  (a Monday)
cron_matches("30 2 * * 1-5", datetime(2026, 1, 10, 2, 30))  # False (a Saturday)

next_run("30 2 * * 1-5", datetime(2026, 1, 9, 3, 0))        # Friday after the run...
# datetime(2026, 1, 12, 2, 30)                              # ...so Monday 02:30
```

## Check your work

```bash
pytest -q
```

## JS → Python

`range(lo, hi + 1, step)` is the loop `for (let i = lo; i <= hi; i += step)` packed into one value, and `set(range(...))` turns it straight into a set. `|=` on a set is an in-place union, like adding every item of one JS `Set` to another.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
