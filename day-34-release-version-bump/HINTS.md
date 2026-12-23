# Hints (smallest nudge first)

1. Split the job in two. For `parse_commit`, one regular expression with `re.fullmatch` can check the whole shape at once: letters, an optional `(...)` group, an optional `!`, then `": "` and at least one character. For `next_version`, turn the commits into a set of "what kinds of bump did I see?" first, and only then decide which one wins.

2. A pattern like `r"(?P<type>[a-z]+)(\([^()]+\))?(?P<bang>!)?: .+"` covers the subject; `m["bang"] is not None` tells you if it's breaking. For the version, `re.fullmatch(r"(v?)(\d+)\.(\d+)\.(\d+)", current)` gives you the prefix and three numbers; convert them with `int()`, then check breaking → feat → fix/perf in that order, resetting the lower numbers to 0.
