# Hints (smallest nudge first)

1. Build `parse_field` from the inside out: `text.split(",")` gives the parts, then `part.partition("/")` splits off an optional step, then the left side is `*`, `"A-B"` (another `partition("-")`), or a single number. Every one of those becomes `range(start, end + 1, step)`. `int("x")` already raises `ValueError` for you, so mostly you just add the range checks.

2. In `cron_matches`, split the expression into exactly five fields and parse each one with its own `(lo, hi)`. For day of week, turn any `7` into `0` in the parsed set, and turn Python's weekday into cron's with `(when.weekday() + 1) % 7`. Then it's five `in` checks joined with `and`. For `next_run`, start at `after.replace(second=0, microsecond=0) + timedelta(minutes=1)` and step a minute at a time until it matches or you pass `after + timedelta(days=366)`. (Parse once before the loop, or it will be slow.)
