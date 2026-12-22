# Day 33 — Preflight Checks

**Phase:** Scripts and tooling · **Time:** ~25 min

Before your training job grabs an expensive GPU node, a preflight script runs a handful of quick shell checks: is the driver there, is the dataset mounted, does the CUDA toolkit report a version. Today those live in a bash script that stops at the first failure and swallows the error message. Rewrite the runner in Python with `subprocess` so every check runs, nothing hangs forever, and the report says *why* each failing check failed.

## Task

Implement `run_preflight(checks, timeout=5.0)` in `solution.py`.

- `checks` is a dict mapping a check name to a command as a **list of args**, e.g. `{"python": ["python3", "--version"]}`. Run each one with `subprocess.run` (no `shell=True`), capturing stdout and stderr as text.
- Return a dict with the **same keys in the same order**, each mapped to a result dict `{"ok": bool, "code": int | None, "output": str}`:
  - **Exit code 0** → `ok=True`, `code=0`, `output` = stdout stripped.
  - **Non-zero exit** → `ok=False`, `code` = the exit code, `output` = stderr stripped, or stdout stripped if stderr is empty.
  - **Took longer than `timeout` seconds** → `ok=False`, `code=None`, `output="timed out after <timeout>s"` (e.g. `timed out after 0.5s`).
  - **Executable doesn't exist** → `ok=False`, `code=None`, `output="command not found: <cmd[0]>"`.
- A failing check must never raise or stop the other checks from running.
- Empty `checks` → `{}`.

### Sample

```python
import sys
py = sys.executable
run_preflight({
    "python": [py, "-c", "print('3.12.4')"],
    "dataset": [py, "-c", "import sys; sys.exit('/mnt/data/fraud not mounted')"],
    "driver": ["nvidia-smi-missing"],
})
```

```python
{
    "python":  {"ok": True,  "code": 0,    "output": "3.12.4"},
    "dataset": {"ok": False, "code": 1,    "output": "/mnt/data/fraud not mounted"},
    "driver":  {"ok": False, "code": None, "output": "command not found: nvidia-smi-missing"},
}
```

(`sys.exit("some message")` prints the message to stderr and exits with code 1.)

## Check your work

```bash
pytest -q
```

## JS → Python

`subprocess.run([...], capture_output=True, text=True)` is Python's `child_process.spawnSync(cmd, args, { encoding: "utf8" })`: you get back an object with `.returncode`, `.stdout` and `.stderr`. Passing a list instead of one string is like `spawn` vs `exec`: no shell gets involved, so spaces and `;` in an argument stay just text.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
