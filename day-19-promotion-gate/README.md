# Day 19 — Promotion Gate
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your CI pipeline retrains the `churn` model every night, and a "promotion gate" step decides whether each candidate may replace the production model. Right now the gate returns `True`/`False`, so the pipeline log just says "blocked" and someone has to dig through eval reports to find out why. You want the gate to **raise specific exceptions** that say exactly what went wrong, and a small runner that turns those into a readable report without swallowing real bugs.

## Task
In `solution.py`, implement:

**1. An exception hierarchy**
- `PromotionError(Exception)`: the base class for every reason a model is blocked.
- `MissingMetricError(PromotionError)`: `MissingMetricError("accuracy")` stores `.metric == "accuracy"`, and `str(err) == "missing or invalid metric: accuracy"`.
- `RegressionError(PromotionError)`: `RegressionError("accuracy", 0.91, 0.87)` stores `.metric`, `.baseline`, `.candidate`, and `str(err) == "accuracy regressed: 0.91 -> 0.87"`.

**2. `check_promotion(candidate, baseline, *, required=("accuracy", "latency_p95_ms"), tolerance=0.02)`** → `None`
- `candidate` and `baseline` are eval reports: `dict`s of metric name → value. If `candidate` isn't a `dict`, raise `TypeError`.
- Go through `required` **in order** and raise on the **first** problem:
  - The candidate's value must exist and convert with `float()` (so `0.93` and `"0.93"` are fine). If it's absent or `None`, raise `MissingMetricError`. If `float()` fails (e.g. `"n/a"`), raise `MissingMetricError` **chained** to the original error with `raise ... from`.
  - If the baseline doesn't have the metric, skip the comparison (new metric, nothing to regress from). Otherwise convert the baseline value with `float()` too.
  - Metrics ending in `_ms` are **lower-is-better**: regression if `candidate > baseline * (1 + tolerance)`. Every other metric is **higher-is-better**: regression if `candidate < baseline * (1 - tolerance)`. Raise `RegressionError(metric, baseline, candidate)` with the float values. Landing exactly on the limit passes.
- Return `None` if everything passes.

**3. `gate_all(runs, baseline, **kwargs)`** → `dict[str, str]`
- `runs` maps run id → candidate report. Call `check_promotion(report, baseline, **kwargs)` for each.
- Result maps run id → `"promote"`, or `"blocked: <str(err)>"` if it raised a `PromotionError` (catch the **base class**, not each subclass).
- Any other exception (like the `TypeError` above) must propagate: a broken report is a bug, not a "blocked" model.

### Sample
```python
baseline = {"accuracy": 0.91, "latency_p95_ms": 120}
runs = {
    "run-41": {"accuracy": 0.92, "latency_p95_ms": 118},
    "run-42": {"accuracy": 0.87, "latency_p95_ms": 110},
    "run-43": {"accuracy": "0.93"},
}
gate_all(runs, baseline)
# -> {"run-41": "promote",
#     "run-42": "blocked: accuracy regressed: 0.91 -> 0.87",
#     "run-43": "blocked: missing or invalid metric: latency_p95_ms"}
```

## Check your work
```bash
pytest -q
```

## JS → Python
`class RegressionError(PromotionError)` is `class RegressionError extends PromotionError` in JS, and `except PromotionError as err:` catches every subclass, like checking `err instanceof PromotionError` in a `catch` block (except Python does the filtering for you and lets anything else keep propagating). Calling `super().__init__(message)` is what gives `str(err)` its text, like `super(message)` setting `err.message`.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
