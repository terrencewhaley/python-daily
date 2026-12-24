# Day 35 — Serving Env Settings

**Phase:** Scripts and tooling · **Time:** ~25 min

Your fraud-model serving container is configured the 12-factor way: Kubernetes injects environment variables like `SERVE_PORT=9000` and `SERVE_DEBUG=yes`. Right now the app reads them with scattered `os.environ.get(...)` calls, so a typo like `SERVE_WORKERS=fuor` crashes deep inside startup, and you fix one bad var only to hit the next on the following deploy. Write one loader that turns the env into a typed, frozen settings object and reports **every** problem in a single error.

## Task

`solution.py` already defines the settings dataclass (don't change it):

```python
@dataclass(frozen=True)
class ServeSettings:
    model_uri: str  # required: no default
    port: int = 8080
    workers: int = 2
    threshold: float = 0.5
    debug: bool = False
    allowed_origins: list[str] = field(default_factory=list)
```

Implement **`load_settings(env=None, prefix="SERVE_")`** → `ServeSettings`

- `env` is a mapping of environment variables. `None` means use `os.environ` (an empty dict `{}` is a real, empty environment).
- Each field reads the env var `prefix + FIELD_NAME_IN_UPPERCASE`, e.g. `SERVE_MODEL_URI`, `SERVE_ALLOWED_ORIGINS`. Ignore every other variable.
- Strip surrounding whitespace from each value. A var that is **missing or blank** uses the field's default. If the field has no default (`model_uri`), that's an error.
- Convert by the field's type:
  - `str` → the stripped text.
  - `int` / `float` → `int(...)` / `float(...)`. Text that doesn't convert is an error.
  - `bool` → `true`, `1`, `yes`, `on` mean `True`; `false`, `0`, `no`, `off` mean `False` (any case). Anything else is an error.
  - `list[str]` → split on commas, strip each item, drop empty items.
- Check **all** fields before failing. If there were any errors, raise one `ValueError` whose message names every bad or missing env var (e.g. `SERVE_PORT`). Otherwise return the `ServeSettings`.

### Sample

```python
env = {
    "SERVE_MODEL_URI": "s3://models/fraud-detector/v7",
    "SERVE_PORT": "9000",
    "SERVE_DEBUG": "yes",
    "SERVE_ALLOWED_ORIGINS": "https://ops.example.com, https://grafana.example.com,",
    "PATH": "/usr/bin",
}
load_settings(env)
# -> ServeSettings(model_uri='s3://models/fraud-detector/v7', port=9000, workers=2,
#                  threshold=0.5, debug=True,
#                  allowed_origins=['https://ops.example.com', 'https://grafana.example.com'])

load_settings({"SERVE_PORT": "eighty", "SERVE_DEBUG": "maybe"})
# ValueError: invalid settings: SERVE_MODEL_URI is required; SERVE_PORT='eighty' is not a valid int;
#             SERVE_DEBUG='maybe' is not a valid bool
```

(Your exact error wording is up to you, as long as every bad var name is in it.)

## Check your work

```bash
pytest -q
```

## JS → Python

In Node you'd read `process.env.SERVE_PORT` and reach for something like `zod` or `envalid` to validate it; Python's `os.environ` is the same string-only dict, and a `@dataclass(frozen=True)` plus `dataclasses.fields()` gives you a tiny typed schema (it's the idea behind `pydantic-settings`). Note `bool("false")` is `True` in Python, just like `Boolean("false")` in JS, so parse booleans explicitly.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
