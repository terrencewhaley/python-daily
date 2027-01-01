# Day 41 — Flaky Test Triage

**Phase:** Scripts and tooling · **Time:** ~25 min

The feature-pipeline repo's CI reruns `pytest --junitxml=report.xml` up to three times before it gives up, and everyone has learned to just hit "re-run" until it goes green. Nobody can say which tests are genuinely broken and which are merely flaky (the drift check that fails one run in three, the latency test that times out when the runner is busy). Write the triage script CI will run after the reruns: read every JUnit XML report and sort the tests into **flaky** and **broken**.

## Task

Implement two functions in `solution.py`. Use the standard library's `xml.etree.ElementTree`.

**`load_junit(path)`** → `dict[str, str]`
- `path` is a `Path` (or `str`) to a JUnit XML report. The root may be `<testsuites>` (wrapping one or more `<testsuite>`) or a single bare `<testsuite>`. Find **every** `<testcase>` however deep it is.
- Key each test as `"<classname>::<name>"` using the `testcase` attributes, e.g. `"tests.test_drift::test_psi_threshold"`. If `classname` is missing or empty, the key is just `name`.
- The value is the outcome:
  - has a `<failure>` **or** `<error>` child → `"failed"`
  - has a `<skipped>` child → `"skipped"`
  - otherwise → `"passed"`
- If the file isn't valid XML, raise `ValueError` with the file's name in the message (e.g. `run-2.xml`). A missing file may raise `FileNotFoundError` as usual.

**`triage_runs(paths)`** → `dict[str, list[str]]`
- `paths` is a list of report files, one per CI run. Load each one.
- Ignore `"skipped"` outcomes entirely. Looking only at a test's passed/failed outcomes across all runs:
  - at least one `"passed"` **and** at least one `"failed"` → **flaky**
  - at least one `"failed"` and **no** `"passed"` → **broken**
  - anything else (always passed, or only ever skipped) → neither
- Return `{"flaky": [...], "broken": [...]}`, each list sorted alphabetically. A test that appears in only some of the reports is judged on the runs it appears in.
- An empty `paths` list → `{"flaky": [], "broken": []}`.

### Sample

`data/` holds the three reports from last night's CI run. A trimmed `run-2.xml`:

```xml
<testsuites>
  <testsuite name="pytest" tests="6" failures="2" errors="1" skipped="2">
    <testcase classname="tests.test_features" name="test_schema_columns" time="0.7"/>
    <testcase classname="tests.test_drift" name="test_psi_threshold" time="3.9">
      <failure message="AssertionError: psi 0.26 &gt; 0.25">...</failure>
    </testcase>
    <testcase classname="tests.test_serving" name="test_predict_latency" time="30.0">
      <error message="TimeoutError: model server did not start">...</error>
    </testcase>
    <testcase classname="tests.test_registry" name="test_push_model" time="0.0">
      <skipped message="REGISTRY_TOKEN not set"/>
    </testcase>
    ...
  </testsuite>
</testsuites>
```

```python
from pathlib import Path
reports = sorted(Path("data").glob("run-*.xml"))

load_junit(reports[1])["tests.test_serving::test_predict_latency"]   # "failed"

triage_runs(reports)
# {
#     "flaky":  ["tests.test_drift::test_psi_threshold",
#                "tests.test_serving::test_predict_latency"],
#     "broken": ["tests.test_features::test_null_rate",
#                "tests.test_registry::test_push_model"],
# }
```

(`test_push_model` failed in run 1 and was skipped in runs 2 and 3, so with skips ignored it only ever failed: broken. `test_gpu_warmup` was skipped every time: neither.)

## Check your work

```bash
pytest -q
```

## JS → Python

`ET.parse(path).getroot()` is like `new DOMParser().parseFromString(xml, "text/xml").documentElement`, and `root.iter("testcase")` plays the role of `getElementsByTagName("testcase")`: it walks the whole tree, not just direct children. Attributes come back with `el.get("name")` (like `el.getAttribute("name")`), and `el.find("failure")` returns `None` when there's no such child.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
