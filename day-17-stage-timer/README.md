# Day 17 — Stage Timer
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your nightly training pipeline runs a handful of stages (`load-data`, `train`, `evaluate`, `push-model`), and when it's slow or fails, nobody can tell *which* stage was to blame. You want a tiny context manager you can wrap around each stage that records how long it took and whether it blew up, without sprinkling `try/finally` and timing code everywhere, plus a one-line summary for the run report.

## Task
In `solution.py`, implement three things:

**1. `StageResult`**, a `@dataclass` with fields, in this order: `name: str`, `seconds: float`, `ok: bool`, `error: str | None = None`.

**2. `timed_stage(name, results, *, clock=time.perf_counter)`**, a context manager used as `with timed_stage("train", results): ...`.
- If `name` is empty or only whitespace, raise `ValueError` **before** the block runs (and record nothing).
- Read `clock()` once when the block starts and once when it ends. `seconds` is end − start, rounded to 3 decimals.
- When the block finishes normally, append `StageResult(name, seconds, ok=True)` to `results`.
- When the block raises, append `StageResult(name, seconds, ok=False, error="<ExceptionType>: <message>")`, e.g. `"TimeoutError: registry did not respond"`, then **let the exception propagate** (don't swallow it).

**3. `summarize(results)`**, returning a `dict`:
- `"total_seconds"`: sum of all `seconds`, rounded to 3 decimals (`0.0` when empty).
- `"failed"`: names of stages with `ok=False`, in the order they ran.
- `"slowest"`: name of the stage with the largest `seconds` (first one wins on a tie), or `None` when empty.

### Sample
```python
ticks = iter([0.0, 1.25, 1.25, 4.0])   # a fake clock: start/end, start/end
results = []

with timed_stage("load-data", results, clock=ticks.__next__):
    pass

try:
    with timed_stage("push-model", results, clock=ticks.__next__):
        raise TimeoutError("registry did not respond")
except TimeoutError:
    pass

results
# -> [StageResult(name='load-data', seconds=1.25, ok=True, error=None),
#     StageResult(name='push-model', seconds=2.75, ok=False, error='TimeoutError: registry did not respond')]

summarize(results)
# -> {"total_seconds": 4.0, "failed": ["push-model"], "slowest": "push-model"}
```

## Check your work
```bash
pytest -q
```

## JS → Python
A `with` block is like a `try { ... } finally { ... }` that someone packaged up for you to reuse: `@contextmanager` lets you write that setup/teardown as one generator function, where everything before `yield` runs on entry and everything after runs on exit. `@dataclass` is roughly a TypeScript `interface` that also writes the constructor, `==`, and a readable `repr` for you.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
