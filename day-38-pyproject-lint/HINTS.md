# Hints (smallest nudge first)

1. Read the file, then `tomllib.loads(text)` gives you a dict; `data.get("project")` is the table you care about. Catch `tomllib.TOMLDecodeError` and re-raise it as `ValueError`. After that it's just a `problems = []` list you `.append()` to, one `if` block per rule, using `.get()` with a default (`[]` or `{}`) for the optional sections.

2. Three regexes with `re.fullmatch` cover the format rules: name `[A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?`, version `\d+\.\d+\.\d+`, entry point `[A-Za-z_][\w.]*:[A-Za-z_]\w*`. For dependencies, `dep.split(";", 1)[0]` drops the marker, and `any(c in req for c in "<>=!~")` checks for a constraint. For the wheel name, `re.sub(r"[-_.]+", "_", name).lower()`.
