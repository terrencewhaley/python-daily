# Day 37 — Pipeline YAML Loader

**Phase:** Scripts and tooling · **Time:** ~25 min

Your nightly fraud-model retrain is described in a `pipeline.yaml` that CI hands to the orchestrator. The file uses `${VAR}` placeholders so the same YAML works in staging and prod, but today nothing checks it: a missing `TRAIN_IMAGE` turns into the literal string `"${TRAIN_IMAGE}"` and the job dies 40 minutes later trying to pull that "image". Write the loader that parses the YAML with PyYAML, fills in environment variables, and rejects a broken pipeline **before** anything runs.

## Task

Implement two functions in `solution.py`. This day adds the `pyyaml` package, so run `pip install -r requirements.txt` from the repo root first.

**`expand_env(value, env)`** → same shape as `value`
- In every **string**, replace `${NAME}` with `env["NAME"]`, and `${NAME:-default}` with `env["NAME"]` if it's set, otherwise `default` (which may be empty). A string can hold several placeholders, mixed with other text.
- `NAME` is uppercase letters, digits and `_`, not starting with a digit.
- `${NAME}` with `NAME` not in `env` (and no default) → `KeyError` whose message includes the name.
- Walk into dicts and lists recursively. Leave everything else (ints, floats, bools, `None`) unchanged. Return new values; don't mutate the input.

**`load_pipeline(path, env=None)`** → `dict`
- `env=None` means use `os.environ`.
- Parse the file with `yaml.safe_load`. Invalid YAML, an empty file, or a top level that isn't a mapping → `ValueError`.
- `"stages"` must be a non-empty list. Each stage must be a mapping with a string `"name"`, and names must be unique. Otherwise → `ValueError`.
- Expand env vars in the whole config, then give every stage the defaults `"gpu": False` and `"retries": 0` (never overwriting values the YAML sets).

### Sample

`data/pipeline.yaml`:
```yaml
name: fraud-retrain
schedule: "0 3 * * *"
registry: ${REGISTRY_URL}
stages:
  - name: extract
    image: python:3.12-slim
    args: ["--since", "${SINCE:-7d}"]
  - name: train
    image: ${TRAIN_IMAGE}
    gpu: true
    retries: 2
  - name: evaluate
    image: python:3.12-slim
```

```python
load_pipeline(Path("data/pipeline.yaml"),
              env={"REGISTRY_URL": "https://models.internal",
                   "TRAIN_IMAGE": "ghcr.io/acme/trainer:1.8"})
# {"name": "fraud-retrain", "schedule": "0 3 * * *",
#  "registry": "https://models.internal",
#  "stages": [
#    {"name": "extract", "image": "python:3.12-slim", "args": ["--since", "7d"], "gpu": False, "retries": 0},
#    {"name": "train", "image": "ghcr.io/acme/trainer:1.8", "gpu": True, "retries": 2},
#    {"name": "evaluate", "image": "python:3.12-slim", "gpu": False, "retries": 0}]}
```

Same file with `TRAIN_IMAGE` unset → `KeyError: 'TRAIN_IMAGE'`.

## Check your work

```bash
pytest -q
```

## JS → Python

`yaml.safe_load(text)` is the `js-yaml` package's `yaml.load(text)`: you get plain dicts and lists back, like `JSON.parse`. Use `safe_load`, never `yaml.load`, because the unsafe loader can build arbitrary Python objects from a file. And `re.sub(pattern, fn, s)` with a function works like JS's `s.replace(/regex/g, (match, g1, g2) => ...)`, except Python passes one match object and replaces every match by default.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
