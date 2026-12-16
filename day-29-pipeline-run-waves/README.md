# Day 29 — Pipeline Run Waves

**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your nightly retraining pipeline runs its stages one at a time, so two training jobs that don't depend on each other still wait in line. You want to read the pipeline's dependency graph and group the stages into **waves**: everything in a wave can run in parallel, and the next wave starts once the whole wave is done. This is the core idea behind Airflow and Kubeflow, and Python ships a module for it: `graphlib`.

## Task

Implement two functions in `solution.py`.

**`plan_waves(stages)`** → `list[list[str]]`

- `stages` maps each stage name to the list of stages it depends on, e.g. `{"train": ["features"], "features": []}`. The dict can be in any order.
- Each stage goes in the **earliest** wave possible: wave 1 has the stages with no dependencies, and every other stage goes in the first wave after all of its dependencies are done.
- Sort the names inside each wave alphabetically, so the plan is the same on every run.
- If a stage depends on a name that isn't a key in `stages` (usually a typo), raise `ValueError` with the missing name in the message. Careful: `graphlib` won't catch this for you.
- If the stages form a cycle, let `graphlib.CycleError` propagate. (It's already a subclass of `ValueError`.)
- No stages → `[]`. Don't mutate `stages`.

**`wall_clock_minutes(waves, minutes)`** → `int`

- `waves` is the output of `plan_waves`, and `minutes` maps each stage name to how long it takes.
- A wave takes as long as its **slowest** stage. Return the total across all waves.
- No waves → `0`.

### Sample

```python
stages = {
    "evaluate": ["train_nn", "train_xgb"],
    "train_xgb": ["build_features"],
    "train_nn": ["build_features"],
    "build_features": ["validate_events", "ingest_labels"],
    "validate_events": ["ingest_events"],
    "ingest_labels": [],
    "ingest_events": [],
}

waves = plan_waves(stages)
# [["ingest_events", "ingest_labels"],
#  ["validate_events"],
#  ["build_features"],
#  ["train_nn", "train_xgb"],
#  ["evaluate"]]

minutes = {
    "ingest_events": 10, "ingest_labels": 4, "validate_events": 3,
    "build_features": 20, "train_nn": 45, "train_xgb": 15, "evaluate": 5,
}
wall_clock_minutes(waves, minutes)
# 83   (10 + 3 + 20 + 45 + 5, down from 102 one at a time)
```

## Check your work

```bash
pytest -q
```

## JS → Python

`plan_waves` works out what `needs:` does in a GitHub Actions workflow, and each wave is like one `await Promise.all([...])` in JS. Node has no built-in topological sort, so you'd reach for an npm package like `toposort`. In Python, `graphlib.TopologicalSorter` comes with the standard library.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
