# Day 28 — Atomic Model Pointer

**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your `fraud-detector` servers poll a small `production.json` file to learn which model version to load. Last night the deploy job crashed halfway through writing it, every server read half a JSON object, and the whole fleet went down. You want a context manager that makes the write **atomic** (readers see the old file or the new one, never a partial one), and a `promote` function that uses it.

## Task

Implement two functions in `solution.py`.

**`atomic_write(path)`**, a context manager used as `with atomic_write(path) as f: f.write(...)`

- `path` is a `pathlib.Path`. Create its parent folder (and any missing ancestors) if needed.
- Yield a text file handle (UTF-8) open for writing on a **temporary file in the same folder** as `path`. Name it `.<filename>.tmp`, e.g. `.production.json.tmp`.
- If the block finishes normally: close the temp file, then move it over `path` with `os.replace` (or `Path.replace`). Until that moment, `path` keeps its old content.
- If the block raises: close and delete the temp file, leave `path` exactly as it was, and let the exception propagate.

**`promote(pointer, version)`** → `dict`

- `pointer` is the `Path` of the JSON file, shaped like `{"current": "v7", "previous": "v6"}`.
- Strip whitespace from `version`. If nothing is left, raise `ValueError` and don't touch the file.
- If the file doesn't exist yet, treat the current version as `None`.
- If `version` is already current, return the existing dict and **don't rewrite the file**. Otherwise a re-run of the deploy job would set `previous` to the current version, and you'd lose your rollback target.
- Otherwise write `{"current": version, "previous": <old current>}` using `atomic_write`, and return that dict.

### Sample

```python
pointer = Path("models/production.json")   # doesn't exist yet

promote(pointer, "v7")   # {"current": "v7", "previous": None}
promote(pointer, "v8")   # {"current": "v8", "previous": "v7"}
promote(pointer, "v8")   # {"current": "v8", "previous": "v7"}  (no-op)

with atomic_write(pointer) as f:
    f.write('{"curr')
    raise RuntimeError("deploy job killed")
# RuntimeError propagates; the file still says v8
```

## Check your work

```bash
pytest -q
```

## JS → Python

In Node you'd do `try { await writeFile(tmp, data); await rename(tmp, path) } catch (e) { await unlink(tmp); throw e }` at every call site. With `@contextmanager` you write that once: code before `yield` is the setup, code after it is the success path, and an error in the `with` block is raised right at the `yield`, so a normal `try`/`except` can catch it.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
