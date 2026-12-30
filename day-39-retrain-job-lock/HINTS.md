# Hints (smallest nudge first)

1. Try the exclusive create first and only look at the old file when it fails: `with path.open("x") as f:` raises `FileExistsError` if the file is already there. That way you never have a gap between "check if it exists" and "create it" where the other scheduler can sneak in.

2. Split it up: a small helper that reads the lock and returns the dict, or `None` if it's missing, not valid JSON (`json.JSONDecodeError`) or the wrong shape (`isinstance(data, dict)`, `isinstance(data.get("owner"), str)`, `isinstance(data.get("acquired_at"), (int, float))`). In `acquire_lock`, on `FileExistsError`: if the helper's result is live, raise `LockHeld(f"... {info['owner']} ...")`; else `path.unlink(missing_ok=True)` and try the exclusive create once more. `release_lock` can use the same helper.
