# Hints (smallest nudge first)

1. Start with the happy path of `atomic_write`: build the temp path with `path.with_name(...)`, open it, `yield` the handle, then replace. Get the sample working, then ask: if the `with` block raises, which line of your function does the error appear on?

2. Put a `with tmp.open("w", encoding="utf-8") as f:` containing just `yield f` inside a `try:`. That inner `with` closes the file either way. In the `except`, delete the temp file with `tmp.unlink(missing_ok=True)` and then use a bare `raise` to pass the error on. Do the replace only after the file is closed and no error happened. For `promote`, work out the old state first (`json.loads(pointer.read_text())` if the file exists, otherwise a dict with `None` values), return early if nothing changes, and only then open `atomic_write`.
