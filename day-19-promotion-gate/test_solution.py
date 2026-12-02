import pytest

from solution import (
    MissingMetricError,
    PromotionError,
    RegressionError,
    check_promotion,
    gate_all,
)

BASELINE = {"accuracy": 0.91, "latency_p95_ms": 120}


def test_sample_gate_report():
    runs = {
        "run-41": {"accuracy": 0.92, "latency_p95_ms": 118},
        "run-42": {"accuracy": 0.87, "latency_p95_ms": 110},
        "run-43": {"accuracy": "0.93"},
    }
    assert gate_all(runs, BASELINE) == {
        "run-41": "promote",
        "run-42": "blocked: accuracy regressed: 0.91 -> 0.87",
        "run-43": "blocked: missing or invalid metric: latency_p95_ms",
    }


def test_exception_classes_carry_details():
    err = RegressionError("accuracy", 0.91, 0.87)
    assert isinstance(err, PromotionError) and isinstance(err, Exception)
    assert (err.metric, err.baseline, err.candidate) == ("accuracy", 0.91, 0.87)
    assert str(err) == "accuracy regressed: 0.91 -> 0.87"

    missing = MissingMetricError("recall")
    assert isinstance(missing, PromotionError)
    assert missing.metric == "recall"
    assert str(missing) == "missing or invalid metric: recall"


def test_regressions_respect_metric_direction():
    # Passing candidate returns None.
    assert check_promotion({"accuracy": 0.95, "latency_p95_ms": 90}, BASELINE) is None

    # Lower-is-better: latency going up too much is a regression.
    with pytest.raises(RegressionError) as info:
        check_promotion({"accuracy": 0.95, "latency_p95_ms": 150}, BASELINE)
    assert (info.value.metric, info.value.baseline, info.value.candidate) == (
        "latency_p95_ms", 120.0, 150.0,
    )

    # First problem in `required` order wins.
    with pytest.raises(RegressionError) as info:
        check_promotion({"accuracy": 0.5, "latency_p95_ms": 150}, BASELINE)
    assert info.value.metric == "accuracy"


def test_exact_tolerance_boundary_passes_and_missing_baseline_skips():
    base = {"accuracy": 0.5, "latency_p95_ms": 100}
    assert check_promotion({"accuracy": 0.375, "latency_p95_ms": 125}, base, tolerance=0.25) is None
    with pytest.raises(RegressionError):
        check_promotion({"accuracy": 0.37, "latency_p95_ms": 100}, base, tolerance=0.25)
    with pytest.raises(RegressionError):
        check_promotion({"accuracy": 0.5, "latency_p95_ms": 126}, base, tolerance=0.25)

    # Baseline has no "recall" yet: any recall value passes.
    report = {"accuracy": 0.91, "latency_p95_ms": 120, "recall": 0.01}
    required = ("accuracy", "latency_p95_ms", "recall")
    assert check_promotion(report, BASELINE, required=required) is None


def test_missing_and_invalid_metrics():
    with pytest.raises(MissingMetricError) as info:
        check_promotion({"accuracy": None, "latency_p95_ms": 100}, BASELINE)
    assert info.value.metric == "accuracy"

    with pytest.raises(MissingMetricError) as info:
        check_promotion({"accuracy": "n/a", "latency_p95_ms": 100}, BASELINE)
    assert info.value.metric == "accuracy"
    assert isinstance(info.value.__cause__, ValueError), "use `raise ... from exc`"

    # A metric only matters if it's required.
    assert check_promotion({"accuracy": 0.95, "latency_p95_ms": 100, "f1": "n/a"}, BASELINE) is None


def test_bad_report_is_a_bug_not_a_block():
    with pytest.raises(TypeError):
        check_promotion(["accuracy", 0.95], BASELINE)
    with pytest.raises(TypeError):
        gate_all({"run-44": {"accuracy": 0.95, "latency_p95_ms": 100}, "run-45": None}, BASELINE)
    assert gate_all({}, BASELINE) == {}
