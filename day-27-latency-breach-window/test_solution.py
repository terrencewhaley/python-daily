import pytest

from solution import latency_breaches

SAMPLE = [120, 130, 400, 500, 450, 300, 90, 80, 70, 60, 600, 700, 650]


def test_sample_reports_each_breach_start_once():
    assert latency_breaches(SAMPLE, window=3, threshold_ms=250) == [
        (3, 343.3),
        (11, 453.3),
    ]


def test_empty_and_short_input_return_empty_list():
    assert latency_breaches([], window=3) == []
    # Huge latencies, but the window never fills.
    assert latency_breaches([900, 900], window=3, threshold_ms=100) == []


def test_works_with_a_generator_and_default_window():
    def stream():
        yield from [100, 100, 100, 100, 100]  # mean 100
        yield from [500, 500]                 # mean 180, then 260 -> breach
        yield from [500, 500, 500]            # still in breach

    assert latency_breaches(stream()) == [(6, 260.0)]


def test_mean_equal_to_threshold_is_not_a_breach():
    assert latency_breaches([200, 300, 200, 300], window=2, threshold_ms=250) == []


def test_breach_from_the_first_full_window_and_floats():
    result = latency_breaches([300.0, 300.6, 10, 10, 299.9, 300.3], window=2, threshold_ms=300)
    assert result == [(1, 300.3), (5, 300.1)]


def test_bad_inputs_raise_value_error():
    with pytest.raises(ValueError):
        latency_breaches([100, 200], window=0)
    with pytest.raises(ValueError):
        latency_breaches([100, -5, 200], window=2)
