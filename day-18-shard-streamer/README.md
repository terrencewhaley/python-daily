# Day 18 — Shard Streamer
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your fraud model's training set is exported nightly as JSON Lines shards in dated folders (`shards/` in this folder is a tiny copy). The real export is 40 GB, so loading it into one big list blows up the training box's memory. You want a pair of **generators** that stream records one at a time from every shard and group them into mini-batches for the training loop, without ever holding the whole dataset.

## Task
Implement two generator functions in `solution.py` (use `yield`, don't build and return a full list):

**`iter_records(root)`** → yields `dict`
- `root` is a `pathlib.Path`. Find every `*.jsonl` file under it, **recursively** (other files, like `README.txt`, are ignored).
- Visit the files in order of their path **relative to `root`**, compared as strings (so `2026-11-30/part-0000.jsonl` comes before `2026-11-30/part-0001.jsonl`, which comes before `2026-12-01/part-0000.jsonl`).
- Within a file, yield each non-blank line parsed as JSON, top to bottom. Skip blank or whitespace-only lines.
- If a line isn't valid JSON, raise `ValueError` with a message that starts with `"<relative path>:<1-based line number>"`, e.g. `"2026-12-01/part-0000.jsonl:2: invalid JSON"`. Records **before** the bad line must still have been yielded (that's what streaming means).
- A folder with no `.jsonl` files yields nothing.

**`batched(items, size)`** → yields `list`
- Group any iterable into lists of `size` items, in order. The last batch may be shorter. Never yield an empty list.
- Raise `ValueError` if `size < 1`.
- Must work on **infinite** iterables (e.g. `itertools.count()`): only pull as many items as the next batch needs.

### Sample
```python
from pathlib import Path
root = Path("shards")

[r["id"] for r in iter_records(root)]
# -> ["txn-001", "txn-002", "txn-003", "txn-004", "txn-005"]

[[r["id"] for r in batch] for batch in batched(iter_records(root), 2)]
# -> [["txn-001", "txn-002"], ["txn-003", "txn-004"], ["txn-005"]]

list(batched("abcdefg", 3))
# -> [["a", "b", "c"], ["d", "e", "f"], ["g"]]
```

## Check your work
```bash
pytest -q
```

## JS → Python
A Python function with `yield` in it works like a JavaScript `function*` generator: calling it runs nothing until you iterate, and `for x in gen` is `for (const x of gen)`. `Path.rglob("*.jsonl")` is Python's built-in recursive glob, no `fs.readdir` recursion or `glob` package needed.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
