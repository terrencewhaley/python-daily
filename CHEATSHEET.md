# Python API cheatsheet

Running list of the Python pieces from each day's problem. Newest day at the bottom.

## Day 01 — Retry with backoff

| Python | What it does | JS equivalent |
|---|---|---|
| `for i in range(1, n + 1):` | Loops `i = 1, 2, ..., n`. The end value is **exclusive**, so `range(1, 5)` gives 1, 2, 3, 4 | `for (let i = 1; i <= n; i++)` |
| `try: ... except SomeError:` | Catches only that error type. Other errors pass through untouched | `try/catch` plus an `instanceof` check |
| `except (A, B):` | Catches either type. Pass a tuple, or a variable holding one | `if (!(e instanceof A \|\| e instanceof B)) throw e` |
| `raise` (bare, inside `except`) | Re-raises the error being handled, with the original traceback | `throw err` inside `catch` |
| `return` inside a loop | Exits the function and the loop immediately | same |
| `min(a, b)` / `max(a, b)` | Smaller / larger of the values | `Math.min` / `Math.max` |
| `2 ** n` | Exponent. Binds tighter than `*` | `2 ** n` |
| `def f(a, *, b=1, c=2):` | Bare `*` makes everything after it keyword-only | destructured options object `{ b = 1, c = 2 }` |
| `sleep=time.sleep` (function as a default arg) | Pass behavior in as a parameter so tests can swap in a fake (dependency injection) | passing a mock `fetch` or fake timer |
| `pytest -q` (run inside the day's folder) | Runs that folder's tests quietly | `jest` |

## Day 02 — Training log metrics

| Python | What it does | JS equivalent |
|---|---|---|
| `line.split()` | Splits a string on any whitespace, ignoring repeated spaces | `line.trim().split(/\s+/)` |
| `s.startswith("epoch=")` | True if the string starts with that prefix | `s.startsWith("epoch=")` |
| `"=" in s` / `"=" not in s` | Substring check on a string; key check on a dict | `s.includes("=")` / `key in obj` |
| `any(cond for x in xs)` | True if any item matches | `xs.some(x => cond)` |
| `all(cond for x in xs)` | True if every item matches | `xs.every(x => cond)` |
| `k, v = s.split("=", 1)` | Destructure. The `1` means split at most once | `const [k, v] = s.split("=")` |
| `a if cond else b` | Ternary (value first, then condition) | `cond ? a : b` |
| `int("3")` / `float("0.5")` | Convert a string to a number. Raises `ValueError` on bad input | `parseInt` / `parseFloat` (which return `NaN` instead) |
| `row = {}` / `row[k] = v` | Empty dict, then set a key | `const row = {}` / `row[k] = v` |
| `continue` | Skip to the next loop iteration. Must be inside a loop | `continue` |
| `[r for r in rows if cond]` | List comprehension used as a filter | `rows.filter(r => cond)` |
| `if not rows:` | An empty list is falsy | `if (rows.length === 0)` (an empty array is truthy in JS!) |
| `lambda r: r[metric]` | A small anonymous function | `r => r[metric]` |
| `min(xs, key=fn)` / `max(xs, key=fn)` | Item with the smallest/largest `fn(item)`. Ties return the first one | `reduce` that keeps the winner |
| `pick = max if flag else min` | Functions are values: store one and call it later | `const pick = flag ? maxBy : minBy` |
