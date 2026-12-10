# Day 25 — Model Tag Picker
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your deploy script picks "the newest model" by sorting registry tags as strings, and yesterday it rolled `fraud-detector-v1.9.3` back out over `v1.10.0`, because `"1.9" > "1.10"` alphabetically. Release candidates (`-rc1`, `-rc2`, …) live in the same registry and must never reach prod by accident. You want a small helper that parses tags properly and picks the real latest version per model.

## Task
Implement two functions in `solution.py`.

**`parse_tag(tag)`** → `tuple[str, tuple[int, int, int], int | None]` as `(model, (major, minor, patch), rc)`
- Strip surrounding whitespace first.
- A valid tag is `<model>-v<major>.<minor>.<patch>`, optionally followed by `-rc<N>`.
- `model` is one or more groups of lowercase letters/digits joined by single hyphens (`fraud-detector`, `churn-model2`).
- Major/minor/patch and `N` are digits; return them as `int`s. `rc` is `None` for a final release.
- Anything else (`""`, `"not-a-tag"`, `"fraud-v1.2"`, `"Fraud-v1.0.0"`, `"fraud-v1.0.0-beta"`) → raise `ValueError`.
- Use the `re` module (`re.fullmatch` with named groups is a nice fit).

**`latest_versions(tags, *, include_rc=False)`** → `dict[str, str]`
- Map each model to its **latest** tag (returned stripped, as written).
- Skip invalid tags silently.
- Compare versions numerically: `1.10.0` beats `1.9.3`.
- With `include_rc=False`, ignore release candidates entirely (a model with only RCs doesn't appear).
- With `include_rc=True`, RCs count, but a release candidate is **older** than the final release of the same version (`2.0.0-rc3` < `2.0.0`), and RCs compare by number (`rc10` > `rc9`).
- No valid tags → `{}`.

### Sample
```python
tags = [
    "fraud-detector-v1.9.3",
    "fraud-detector-v1.10.0",
    "fraud-detector-v2.0.0-rc1",
    "churn-model-v0.4.1",
    "churn-model-v0.4.1-rc2",
    "churn-model-v0.12.0-rc10",
    "not-a-tag",
]

parse_tag("fraud-detector-v2.0.0-rc1")
# ("fraud-detector", (2, 0, 0), 1)

latest_versions(tags)
# {"fraud-detector": "fraud-detector-v1.10.0", "churn-model": "churn-model-v0.4.1"}

latest_versions(tags, include_rc=True)
# {"fraud-detector": "fraud-detector-v2.0.0-rc1", "churn-model": "churn-model-v0.12.0-rc10"}
```

## Check your work
```bash
pytest -q
```

## JS → Python
`re.fullmatch(pattern, s)` is like JS `/^...$/.exec(s)`, and `m["major"]` reads a named group the way `m.groups.major` does in JS. Python compares tuples element by element, so `max(items, key=lambda t: (1, 10, 0))` does in one line what a hand-written JS comparator function does in `arr.sort((a, b) => ...)`.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
