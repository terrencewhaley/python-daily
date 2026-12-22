# Hints (smallest nudge first)

1. `subprocess.run` doesn't raise on a non-zero exit unless you pass `check=True`, so you can just read `.returncode`. The two cases that *do* raise are the timeout and the missing executable. Which exception types are those?

2. Call `subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)` inside a `try`, with `except subprocess.TimeoutExpired:` and `except FileNotFoundError:` branches that build the `code=None` results. For the output fallback, `stderr.strip() or stdout.strip()` works because an empty string is falsy.
