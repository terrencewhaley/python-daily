# Day 39 — Retrain Job Lock

**Phase:** Scripts and tooling · **Time:** ~25 min

Your nightly `retrain.py` runs from cron on two scheduler boxes for redundancy. Last week both fired at 02:00, both trained the fraud model, and both pushed `fraud-detector:v19` to the registry two minutes apart with different weights. Add a lock file so only one run can work at a time, and so a run that crashed hours ago and left its lock behind doesn't block every run after it.

## Task

Implement two functions in `solution.py`. `LockHeld` is already defined for you.

**`acquire_lock(path, owner, *, now, stale_after=3600.0)`** → `dict`
- `owner` that is empty or only whitespace → `ValueError` (and no file is created).
- Create `path`'s parent directories if they don't exist.
- Create the lock file **exclusively** (opening it must fail if the file already exists, so two runs can never both create it) and write JSON `{"owner": owner, "acquired_at": now}`. Return that same dict.
- If the file already exists, read it:
  - It's **live** if it's a JSON object whose `"owner"` is a string, whose `"acquired_at"` is a number, and `now - acquired_at < stale_after`. Then raise `LockHeld` with a message that includes the existing owner, and leave the file alone.
  - Otherwise it's **stale** (too old, not valid JSON, or the wrong shape): delete it and take the lock as above.

**`release_lock(path, owner)`** → `bool`
- If the file exists and its `"owner"` equals `owner`, delete it and return `True`.
- Otherwise (file missing, someone else's lock, unreadable file) return `False` and delete nothing.

### Sample

```python
from pathlib import Path

lock = Path("/var/run/ml/retrain.lock")

acquire_lock(lock, "sched-a:retrain-0412", now=1000.0)
# {"owner": "sched-a:retrain-0412", "acquired_at": 1000.0}

acquire_lock(lock, "sched-b:retrain-0413", now=1060.0)
# raises LockHeld("... sched-a:retrain-0412 ...")

release_lock(lock, "sched-b:retrain-0413")   # False, not theirs
release_lock(lock, "sched-a:retrain-0412")   # True, file is gone

# a crashed run left this behind 2 hours ago:
lock.write_text('{"owner": "sched-a:retrain-0399", "acquired_at": 0.0}')
acquire_lock(lock, "sched-b:retrain-0414", now=7200.0)
# {"owner": "sched-b:retrain-0414", "acquired_at": 7200.0}
```

## Check your work

```bash
pytest -q
```

## JS → Python

`open(path, "x")` is Node's `fs.openSync(path, "wx")`: create the file, or fail if it exists. In Python the failure is a `FileExistsError` you catch with `except`, instead of checking `err.code === "EEXIST"`. And `path.unlink(missing_ok=True)` is `fs.rmSync(path, { force: true })`.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
