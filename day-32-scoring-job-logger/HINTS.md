# Hints (smallest nudge first)

1. Watch out for `env or os.environ`: an empty dict is falsy, so `{}` would quietly turn into the real environment. Check `env is None` instead. For the "no duplicate lines" rule, look at what's already in `logger.handlers` before you add one.

2. Normalize with `env.get("LOG_LEVEL", "INFO").upper()` and check it against a set of the five valid names; `logger.setLevel()` accepts the name string directly. Calling `logger.handlers.clear()` before `addHandler(...)` keeps it at one handler. In `score_batch`, `isinstance(prob, (int, float))` tells you whether the row is usable, and `f"{prob!r}"` / `f"{prob:.2f}"` give you the two formats.
