# Hints (smallest nudge first)

1. For `load_junit`, you don't need to care whether the root is `<testsuites>` or `<testsuite>`: `ET.parse(path).getroot().iter("testcase")` finds test cases at any depth. For the outcome, check `case.find("failure") is not None` (and the same for `error`, then `skipped`). Wrap the parse in `try/except ET.ParseError` and re-raise as a `ValueError` that includes `Path(path).name`.

2. For `triage_runs`, collect every test's outcomes across runs into a `defaultdict(set)`: `outcomes[test_id].add(outcome)` for each report. Then for each test, throw away `"skipped"` and look at what's left: `{"passed", "failed"}` is flaky, `{"failed"}` alone is broken. Finish with `sorted(...)` on each list.
