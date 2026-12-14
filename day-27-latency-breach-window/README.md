# Day 27 — Latency Breach Window

**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your `recsys-api` model server has a latency SLO, and the current alert fires on every single slow request, so one cold-start blip pages on-call at 3 a.m. You want to alert on the **rolling mean** of the last few requests instead, and only once per episode: page when the window first goes over the limit, then stay quiet until it recovers. Time to meet `collections.deque`.

## Task

Implement `latency_breaches(samples, *, window=5, threshold_ms=250.0)` in `solution.py`. It returns a `list` of `(index, rolling_mean)` tuples.

- `samples` is any iterable of latencies in milliseconds (`int` or `float`): a list, or a generator streaming from a log, so loop over it **once** and don't call `len()` on it.
- Keep only the last `window` samples. Use `collections.deque(maxlen=window)` rather than slicing or `list.pop(0)`.
- Once the window is full, compute the rolling mean after each new sample, rounded to 1 decimal place.
- The window is **in breach** when its mean is strictly greater than `threshold_ms` (equal is fine).
- Record `(index, mean)` only when a breach **starts**: the window is in breach now and was not in breach at the previous sample (or there was no full window before). `index` is the 0-based position of the sample that tipped it over.
- `window < 1` → raise `ValueError`.
- A negative latency → raise `ValueError` (a negative duration means the logger is broken).
- Fewer than `window` samples, or no samples at all → `[]`.

### Sample

```python
samples = [120, 130, 400, 500, 450, 300, 90, 80, 70, 60, 600, 700, 650]

latency_breaches(samples, window=3, threshold_ms=250)
# [(3, 343.3), (11, 453.3)]
```

Index 3 starts the first breach (mean of 130, 400, 500). Indexes 4–6 stay in breach, so they're not reported again. Index 7 recovers (156.7), and index 11 starts a new episode.

## Check your work

```bash
pytest -q
```

## JS → Python

In JS you'd keep a sliding window with `arr.push(x); if (arr.length > n) arr.shift();`, and `shift()` copies the whole array every time. A `deque(maxlen=n)` is a double-ended queue that drops the oldest item automatically on `append`, in O(1), and you can still `sum()` it and `len()` it like a list.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
