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

## Day 03 — Env config diff

| Python | What it does | JS equivalent |
|---|---|---|
| `a.keys() - b.keys()` | Keys in `a` but not in `b` (set difference) | `Object.keys(a).filter(k => !(k in b))` |
| `a.keys() & b.keys()` | Keys in both (intersection) | `Object.keys(a).filter(k => k in b)` |
| `a.keys() \| b.keys()` | Keys in either (union) | `new Set([...Object.keys(a), ...Object.keys(b)])` |
| `set(xs)` | Builds a set from any iterable | `new Set(xs)` |
| `sorted(iterable)` | Returns a **new** sorted list. Works on sets, generators, and dict items | `[...xs].sort()` |
| `sorted(d.items())` | Sorts `(key, value)` pairs by key (tuples compare by first element first) | `Object.entries(d).sort(([a], [b]) => a.localeCompare(b))` |
| `{k: v for k in xs if cond}` | Dict comprehension | `Object.fromEntries(xs.filter(...).map(k => [k, v]))` |
| `for k, (a, b) in d.items():` | Unpacks nested tuples right in the loop header | `for (const [k, [a, b]] of Object.entries(d))` |
| `s.endswith(("_A", "_B"))` | True if the string ends with **any** of the suffixes in the tuple | `["_A", "_B"].some(x => s.endsWith(x))` |
| `def outer(): def inner(): ...` | A function defined inside a function, which can see the outer function's variables | nested function / arrow inside a function |
| `d.pop(k, None)` | Removes a key **from the caller's dict too** (dicts are passed by reference) | `delete obj[k]` |
| `result or ["no changes"]` | Returns the fallback if `result` is empty (falsy) | `result.length ? result : ["no changes"]` |

## Day 04 — Dataset split & batches

| Python | What it does | JS equivalent |
|---|---|---|
| `items[a:b]` | Slice from index `a` up to (not including) `b`. `b` is an **end position**, not a count. Never throws past the end | `items.slice(a, b)` |
| `items[start:start + count]` | The "start plus count" pattern: `count` items beginning at `start` (val split, batches, pagination) | `items.slice(start, start + count)` |
| `items[n:]` / `items[:n]` | Omit an end to go to the end; omit the start to begin at 0 | `items.slice(n)` / `items.slice(0, n)` |
| `chunk[0]` / `chunk[-1]` | First item / last item. Negative indexes count from the end | `chunk[0]` / `chunk.at(-1)` |
| `range(0, len(xs), step)` | Counts `0, step, 2*step, ...` while below `len(xs)`. Gives each batch's start index | `for (let i = 0; i < xs.length; i += step)` |
| `for n, x in enumerate(xs, start=1):` | Index and item together, with the counter starting at 1 | `xs.forEach((x, i) => { const n = i + 1 })` |
| `f"batch {n}/{total}: {first}"` | f-string: any expression goes inside `{}` | `` `batch ${n}/${total}: ${first}` `` |
| `if ...: ... else: ...` | `else` runs only when the `if` didn't. Without it, code after the `if` runs either way | `if (...) {...} else {...}` |
| `a, b, c = some_tuple` / `return x, y, z` | Unpack a tuple; return several values as a tuple | `const [a, b, c] = arr` / `return [x, y, z]` |
| `if train < 0 or val < 0:` | `or` / `and` / `not` instead of `\|\|` / `&&` / `!`. Write the *bad* cases directly rather than negating a big "good" condition | `if (train < 0 \|\| val < 0)` |

## Day 05 — Image tag audit

| Python | What it does | JS equivalent |
|---|---|---|
| `s.strip()` / `lstrip()` / `rstrip()` | Trim whitespace from both ends / left / right. Returns a new string | `s.trim()` / `trimStart()` / `trimEnd()` |
| `s.split("/")` | Cut a string into a list at every `/`. `"".split("/")` gives `['']`, not `[]` | `s.split("/")` |
| `s.rsplit(":", 1)` | Cut **once**, starting from the right: always at most 2 pieces | `[s.slice(0, s.lastIndexOf(":")), s.slice(s.lastIndexOf(":") + 1)]` |
| `name, tag = s.rsplit(":", 1)` | Unpack the 2 pieces into 2 names. Raises `ValueError` if there's no `:`, so check `":" in s` first | `const [name, tag] = ...` |
| `":" in s` / `x not in xs` | Substring / membership test | `s.includes(":")` / `!xs.includes(x)` |
| `a and (b or c or d)` | Each test needs its own `in`: `"." in s or ":" in s`, **not** `"." or ":" in s` | `a && (b \|\| c \|\| d)` |
| `"/".join(parts)` | Glue a list into a string. Called **on the separator** | `parts.join("/")` |
| `parts[:-1] + [name]` | Everything except the last item, with a new last item added | `[...parts.slice(0, -1), name]` |
| `raise ValueError("msg")` | Throw an error (creating it isn't enough; you need `raise`) | `throw new Error("msg")` |
| `try: ... except ValueError: ...` | Catch one kind of error. Keep only the line that can fail inside `try` | `try {...} catch (e) {...}` |
| `results.append(x)` | Add to the end of a list | `results.push(x)` |
| `range(1, n)` vs `enumerate(xs, start=1)` | `range` gives **only numbers** and stops before `n`. `enumerate` gives **(number, item) pairs** | `for (let i = 1; i < n; i++)` vs `xs.forEach((x, i) => ...)` |
