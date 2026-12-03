# Day 20 — Model Version Record
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your team's model registry API returns every model version as a loose `dict`, and the deploy scripts poke at it with `entry["version"]`, `entry.get("stage")` and friends. Last week a typo (`entry["stgae"]`) and a version that came back as `"v7"` instead of `7` both slipped through and broke a rollout. You want a small typed **dataclass** that validates registry entries once at the edge, so the rest of the code can trust them.

## Task
In `solution.py`, implement:

**1. `ModelVersion` as a `@dataclass`** with these fields, in this order:
- `name: str`
- `version: int`
- `stage: str = "staging"`
- `metrics: dict[str, float]`, defaulting to a **new empty dict for each instance** (two versions must never share one dict).

It should also have:
- `__post_init__`: raise `ValueError` if `stage` isn't one of `STAGES` (`"staging"`, `"production"`, `"archived"`) or if `version < 1`.
- A read-only **property** `ref` → `"fraud-detector:v7"` (name, colon, `v`, version).
- A **classmethod** `from_dict(data)` that builds a `ModelVersion` from a registry entry:
  - `name` and `version` are required (a missing one raises `KeyError`, which happens naturally).
  - `version` may arrive as `7`, `"7"` or `"v7"`; always store it as the `int` `7`.
  - `stage` and `metrics` are optional (use the dataclass defaults when absent).
  - Ignore any other keys (the registry sends things like `"created_by"`).

**2. `latest_by_name(versions)`** → `dict[str, ModelVersion]`
- For each model name, return its highest-`version` entry, **skipping `"archived"` ones**.
- Empty input → `{}`.

Because it's a dataclass, you get `__init__`, `__repr__` and `__eq__` for free: `ModelVersion("a", 1) == ModelVersion("a", 1)` is `True`.

### Sample
```python
entry = {
    "name": "fraud-detector",
    "version": "v7",
    "stage": "production",
    "metrics": {"auc": 0.94},
    "created_by": "ci-bot",
}
mv = ModelVersion.from_dict(entry)
mv      # -> ModelVersion(name='fraud-detector', version=7, stage='production', metrics={'auc': 0.94})
mv.ref  # -> 'fraud-detector:v7'

latest_by_name([
    ModelVersion("fraud-detector", 7, "production"),
    ModelVersion("fraud-detector", 8),
    ModelVersion("churn", 3),
    ModelVersion("churn", 4, "archived"),
])
# -> {"fraud-detector": ModelVersion("fraud-detector", 8), "churn": ModelVersion("churn", 3)}
```

## Check your work
```bash
pytest -q
```

## JS → Python
A `@dataclass` is like a TypeScript `interface` plus the boring constructor you'd write for it: you declare typed fields once and Python generates `__init__`, `__repr__` and `__eq__` (structural equality, which JS objects don't give you with `===`). `@classmethod def from_dict(cls, ...)` is a `static fromJSON()` factory, and `@property` is a JS `get ref() { ... }`.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
