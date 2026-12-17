# Hints (smallest nudge first)

1. Both `merge` and `groupby` take a `key=` function, just like `sorted`. For each one, ask: which field of `line.split()` should it look at? Also, `merge` takes its inputs as separate arguments, so you'll need `*` to spread a list of them.

2. For `merge_logs`, wrap each source in a small generator that strips lines and drops blanks, then `yield from merge(*cleaned, key=...)`. A helper function with `yield` keeps this readable. For `version_timeline`, loop with `for version, group in groupby(lines, key=...)`. Each `group` is a one-shot iterator that's only good until the next loop step, so turn it into a list of timestamps right away. The first item, the last item and the length give you the rest of the tuple.
