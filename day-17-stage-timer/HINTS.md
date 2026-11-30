# Hints (smallest nudge first)

1. For the dataclass, just list the fields with type annotations inside the class (`name: str`, ...), giving `error` a default of `None`. For `timed_stage`, `@contextmanager` turns a generator into a context manager: do your setup, `yield` exactly once (that's where the `with` block's body runs), then do your cleanup. If the body raises, the exception pops out *at the `yield` line*.

2. Check the name first (`if not name.strip(): raise ValueError(...)`), then `start = clock()`, and wrap the `yield` in `try: ... except Exception as exc: ... raise` with an `else:` for the success path. In the `except`, record `f"{type(exc).__name__}: {exc}"` and use a bare `raise` to re-throw. For `summarize`, `max(results, key=lambda r: r.seconds)` returns the first item on a tie.
