from pathlib import Path

import pytest

from solution import load_junit, triage_runs

DATA = Path(__file__).parent / "data"
REPORTS = sorted(DATA.glob("run-*.xml"))


def write(tmp_path, name, xml):
    path = tmp_path / name
    path.write_text(xml, encoding="utf-8")
    return path


def test_load_junit_sample_report():
    assert load_junit(REPORTS[1]) == {
        "tests.test_features::test_schema_columns": "passed",
        "tests.test_features::test_null_rate": "failed",
        "tests.test_drift::test_psi_threshold": "failed",
        "tests.test_serving::test_predict_latency": "failed",  # <error> counts as failed
        "tests.test_serving::test_gpu_warmup": "skipped",
        "tests.test_registry::test_push_model": "skipped",
    }


def test_bare_testsuite_root_and_missing_classname(tmp_path):
    path = write(tmp_path, "single.xml", """<?xml version="1.0"?>
<testsuite name="pytest" tests="3">
  <testcase classname="tests.test_split" name="test_ratio"/>
  <testcase name="test_smoke"/>
  <testcase classname="" name="test_imports"><error message="ImportError"/></testcase>
</testsuite>
""")
    assert load_junit(str(path)) == {
        "tests.test_split::test_ratio": "passed",
        "test_smoke": "passed",
        "test_imports": "failed",
    }


def test_triage_sample_runs():
    assert triage_runs(REPORTS) == {
        "flaky": [
            "tests.test_drift::test_psi_threshold",
            "tests.test_serving::test_predict_latency",
        ],
        "broken": [
            "tests.test_features::test_null_rate",
            "tests.test_registry::test_push_model",
        ],
    }


def test_skips_never_make_a_test_flaky_and_partial_reports(tmp_path):
    run_a = write(tmp_path, "a.xml", """<testsuites><testsuite name="pytest">
  <testcase classname="t" name="test_cache"><skipped/></testcase>
  <testcase classname="t" name="test_only_in_a"><failure/></testcase>
  <testcase classname="t" name="test_steady"/>
</testsuite></testsuites>""")
    run_b = write(tmp_path, "b.xml", """<testsuites><testsuite name="pytest">
  <testcase classname="t" name="test_cache"/>
  <testcase classname="t" name="test_steady"/>
</testsuite></testsuites>""")
    assert triage_runs([run_a, run_b]) == {"flaky": [], "broken": ["t::test_only_in_a"]}


def test_empty_paths():
    assert triage_runs([]) == {"flaky": [], "broken": []}


def test_malformed_xml_raises_value_error_with_filename(tmp_path):
    bad = write(tmp_path, "run-truncated.xml", "<testsuites><testsuite name='pytest'><testcase")
    with pytest.raises(ValueError, match="run-truncated.xml"):
        load_junit(bad)
    with pytest.raises(ValueError, match="run-truncated.xml"):
        triage_runs([REPORTS[0], bad])
