# Hints (smallest nudge first)

1. `TopologicalSorter` accepts a dict in exactly the shape of `stages`. Its `static_order()` method gives you one flat list, which loses the waves, so look in the `graphlib` docs at the other way to use it: `prepare()`, `is_active()`, `get_ready()` and `done()`.

2. Check for unknown dependencies first, with a loop over `stages.items()`. Then create the sorter and call `prepare()` (this is where a cycle raises). While the sorter is active, `get_ready()` hands you every stage that can run now: that's one wave. Save a sorted copy, then tell the sorter the whole wave finished with `done(*wave)`, where `*` spreads the list like `...wave` in JS. For `wall_clock_minutes`, think of a `sum(...)` with a `max(...)` inside it.
