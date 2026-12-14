# Hints (smallest nudge first)

1. You need three pieces of state outside the loop: the `deque(maxlen=window)`, the list of results, and a boolean like `in_breach = False` that remembers whether the *previous* full window was over the limit. Loop with `for i, ms in enumerate(samples):` so you get the index for free.

2. Inside the loop: validate `ms`, then `recent.append(ms)` (the deque drops the oldest on its own). If `len(recent) < window`, `continue`. Otherwise `mean = round(sum(recent) / window, 1)`, `breaching = mean > threshold_ms`, append `(i, mean)` only when `breaching and not in_breach`, and finally set `in_breach = breaching`. Check `window < 1` before the loop starts.
