# Day 32 — Scoring Job Logger

**Phase:** Scripts and tooling · **Time:** ~25 min

Your nightly fraud-scoring batch job is full of `print()` calls. In prod it floods the CI logs with one line per transaction, and when it does skip a bad row, that warning gets lost in the noise. Swap the prints for the `logging` module, with the verbosity controlled by a `LOG_LEVEL` environment variable, so prod runs quietly and you can turn on `LOG_LEVEL=debug` when something looks off.

## Task

Implement two functions in `solution.py`.

**`setup_logger(name, env=None, stream=None)`** → `logging.Logger`

- `env` is a mapping of environment variables. `None` means use `os.environ`. (An empty dict `{}` is a real, empty environment, not "use `os.environ`".)
- Read `LOG_LEVEL` from `env`, case-insensitive (`debug`, `Debug`, `DEBUG` all work). If it's missing, use `INFO`.
- Valid levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Anything else → raise `ValueError` whose message includes the bad value.
- Get the logger with `logging.getLogger(name)` and set its level.
- Give it exactly **one** `logging.StreamHandler(stream)` with the format `"%(levelname)s %(name)s: %(message)s"`. Calling `setup_logger` again with the same name must **not** add a second handler (no duplicated lines).
- Set `logger.propagate = False` so messages don't also go to the root logger.

**`score_batch(rows, logger)`** → `int`

Each row is a dict like `{"id": "tx-1", "prob": 0.91}`.

- If `prob` is missing or isn't an `int`/`float`, log a **warning**: `skipping row <id>: bad prob <prob!r>` and skip it.
- Otherwise log a **debug** line: `row <id> prob=<prob with 2 decimals>`. A row is *flagged* when `prob >= 0.5`.
- At the end, log an **info** line: `scored <n> rows, flagged <k>, skipped <s>` (`n` counts only the rows that weren't skipped).
- Return the number of flagged rows.

### Sample

```python
import io
buf = io.StringIO()
log = setup_logger("fraud-scorer", env={"LOG_LEVEL": "info"}, stream=buf)
rows = [
    {"id": "tx-1", "prob": 0.91},
    {"id": "tx-2", "prob": 0.12},
    {"id": "tx-3", "prob": None},
    {"id": "tx-4", "prob": 0.5},
]
score_batch(rows, log)   # → 2
print(buf.getvalue())
```

```
WARNING fraud-scorer: skipping row tx-3: bad prob None
INFO fraud-scorer: scored 3 rows, flagged 2, skipped 1
```

With `LOG_LEVEL=debug` you'd also see `DEBUG fraud-scorer: row tx-1 prob=0.91` and so on.

## Check your work

```bash
pytest -q
```

## JS → Python

`logging` is like `pino` or `winston` built into the stdlib: you get a named logger, and levels filter what's printed, so `logger.debug(...)` costs nothing in prod. Unlike `console.log`, where the output goes is configured once, on handlers, not at every call site.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
