# Hints (smallest nudge first)

1. `root.rglob("*.jsonl")` finds the shards; `path.relative_to(root).as_posix()` gives the `"2026-11-30/part-0000.jsonl"` string to sort by (`sorted(..., key=...)`). Open each file with `with path.open() as f:` and loop over `f` directly: a file object is itself a lazy iterator of lines, so pair it with `enumerate(f, start=1)` for line numbers.

2. In `iter_records`, wrap `json.loads(line)` in `try/except json.JSONDecodeError as exc:` and `raise ValueError(f"{rel}:{lineno}: invalid JSON") from exc`; otherwise `yield` the record. For `batched`, turn the input into one iterator with `it = iter(items)`, then loop: `batch = list(itertools.islice(it, size))`; stop when the batch is empty, otherwise `yield batch`.
