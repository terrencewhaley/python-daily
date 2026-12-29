# Day 38 — Pyproject Lint

**Phase:** Scripts and tooling · **Time:** ~25 min

Your team packages the fraud-model client as a pip package, `fraud-client`, built from a `pyproject.toml`. Last release the publish job failed *after* the wheel was built because the version was `1.5` instead of `1.5.0`, and the release before that shipped a `fraud-health` command that crashed on startup because its entry point had no `:function` part. Write the lint step CI runs first, using the stdlib's `tomllib`, plus the helper that predicts the wheel's filename so the upload step knows what to look for.

## Task

Implement two functions in `solution.py`. No new packages: `tomllib` is built into Python 3.11+.

**`lint_pyproject(path)`** → `list[str]` of problems (empty list = all good)
- Parse the file with `tomllib`. Invalid TOML → `ValueError`.
- No `[project]` table → return exactly `["missing [project] table"]`.
- Otherwise check these, in this order, adding one message per problem:
  1. **name**: missing → `"project.name is missing"`. Must start and end with a letter or digit and contain only letters, digits, `.`, `_`, `-` (any case); otherwise → `"project.name '<name>' is not a valid package name"`.
  2. **version**: skip this check if `"version"` is in the `dynamic` list. Missing → `"project.version is missing"`. Must be `X.Y.Z` (three dot-separated integers); otherwise → `"project.version '<version>' is not X.Y.Z"`.
  3. **requires-python** missing → `"project.requires-python is missing"`.
  4. **dependencies** (optional list): a dependency needs a version constraint, meaning one of `< > = ! ~` appears **before** any `;` (the part after `;` is an environment marker like `python_version < '3.11'`, which doesn't count). Otherwise → `"dependency '<dep>' has no version constraint"`, with the dependency string stripped of surrounding whitespace.
  5. **scripts** (optional `[project.scripts]` table): each value must look like `module.path:function` (dotted Python identifiers, one colon, one identifier). Otherwise → `"script '<script>' has bad entry point '<value>'"`.
- Only `[project]` is checked; ignore `[build-system]`.

**`wheel_filename(name, version)`** → `str`
- Build a pure-Python wheel name: `<name>-<version>-py3-none-any.whl`, where the name is lowercased and every run of `-`, `_`, `.` becomes a single `_`.

### Sample

`data/pyproject.toml` (below its `[build-system]` table):
```toml
[project]
name = "fraud-client"
version = "1.5"
description = "Client for the fraud-detector serving API"
dependencies = [
    "httpx>=0.27,<1",
    "pydantic~=2.7",
    "numpy",
    "tomli; python_version < '3.11'",
]

[project.scripts]
fraud-score = "fraud_client.cli:main"
fraud-health = "fraud_client.health"
```

```python
lint_pyproject(Path("data/pyproject.toml"))
# ["project.version '1.5' is not X.Y.Z",
#  "project.requires-python is missing",
#  "dependency 'numpy' has no version constraint",
#  "dependency 'tomli; python_version < '3.11'' has no version constraint",
#  "script 'fraud-health' has bad entry point 'fraud_client.health'"]

wheel_filename("Fraud.Client", "2.0.0")
# "fraud_client-2.0.0-py3-none-any.whl"
```

## Check your work

```bash
pytest -q
```

## JS → Python

`pyproject.toml` is Python's `package.json`: `[project]` holds name, version and `dependencies`, and `[project.scripts]` is the `"bin"` field, mapping a command name to the function `pip` wires up as a CLI. `tomllib.loads(text)` is the TOML version of `JSON.parse`, returning plain dicts and lists (it's read-only; there's no `tomllib.dumps`).

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
