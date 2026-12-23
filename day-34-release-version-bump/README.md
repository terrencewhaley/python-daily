# Day 34 — Release Version Bump

**Phase:** Scripts and tooling · **Time:** ~25 min

Your team ships the model-serving client as a pip package, `fraud-client`, and every release someone eyeballs the commit log to decide whether it's `1.4.3` or `1.5.0` or `2.0.0`. Get it wrong and a breaking change sneaks out as a patch, and every pipeline that pinned `fraud-client~=1.4` breaks overnight. Write the helper your release CI job will call: read the commit subjects since the last tag (written in the [Conventional Commits](https://www.conventionalcommits.org/) style) and work out the next [semantic version](https://semver.org/).

## Task

Implement two functions in `solution.py`.

**`parse_commit(subject)`** → `tuple[str, bool] | None`

A conventional commit subject looks like `type(optional-scope)!: description`:

```
feat(batch): add parquet output
fix: handle empty score column
refactor(api)!: drop the v1 /predict route
```

- `type` is one or more lowercase letters (`feat`, `fix`, `docs`, …).
- The `(scope)` part is optional. If present it's non-empty and has no parentheses inside.
- A `!` right before the `:` marks a **breaking** change.
- After the `:` comes exactly one space, then a non-empty description.
- Return `(type, breaking)`, e.g. `("refactor", True)`. If the subject doesn't match this shape (`"Merge branch 'main'"`, `"Fix: typo"`, `"feat:no space"`, `"feat: "`), return `None`.

**`next_version(current, subjects)`** → `str`

- `current` is `MAJOR.MINOR.PATCH` (non-negative integers), optionally with a leading `v`. Keep the `v` in the result if it was there. Anything else (`"1.2"`, `"1.2.x"`, `""`, `"v1.2.3-rc1"`) → raise `ValueError`.
- Look at every subject that parses (skip the ones that return `None`) and apply the **single biggest** bump:
  - any breaking change → **major**: `1.4.2` → `2.0.0`
  - otherwise any `feat` → **minor**: `1.4.2` → `1.5.0`
  - otherwise any `fix` or `perf` → **patch**: `1.4.2` → `1.4.3`
  - otherwise (only `docs`, `chore`, `ci`, `test`, …, or no subjects at all) → no release, return `current` unchanged.
- It's one bump per release, not one per commit: three `feat`s still go `1.4.2` → `1.5.0`.

### Sample

```python
next_version("v1.4.2", [
    "fix: handle empty score column",
    "feat(batch): add parquet output",
    "docs: update README",
    "Merge branch 'main' into release",
])
```

```python
"v1.5.0"
```

## Check your work

```bash
pytest -q
```

## JS → Python

This is what `semantic-release` or `standard-version` do in the npm world. Python's `re.fullmatch(pattern, s)` is like a JS regex anchored with `^…$`, and named groups `(?P<type>…)` work like JS's `(?<type>…)`, read back with `m["type"]` instead of `m.groups.type`.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
