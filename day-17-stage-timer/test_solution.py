import pytest

from solution import StageResult, summarize, timed_stage


def fake_clock(*ticks):
    return iter(ticks).__next__


def test_sample_success_and_failure():
    clock = fake_clock(0.0, 1.25, 1.25, 4.0)
    results = []
    with timed_stage("load-data", results, clock=clock):
        pass
    with pytest.raises(TimeoutError, match="registry did not respond"):
        with timed_stage("push-model", results, clock=clock):
            raise TimeoutError("registry did not respond")
    assert results == [
        StageResult("load-data", 1.25, True),
        StageResult("push-model", 2.75, False, "TimeoutError: registry did not respond"),
    ]
    assert summarize(results) == {
        "total_seconds": 4.0,
        "failed": ["push-model"],
        "slowest": "push-model",
    }


def test_seconds_are_rounded_to_3_decimals():
    results = []
    with timed_stage("train", results, clock=fake_clock(10.0, 13.14159)):
        pass
    assert results == [StageResult("train", 3.142, True, None)]


def test_exception_is_not_swallowed_and_keeps_its_type():
    results = []
    with pytest.raises(KeyError):
        with timed_stage("evaluate", results, clock=fake_clock(0.0, 0.5)):
            {}["accuracy"]
    assert results[0].ok is False
    assert results[0].error == "KeyError: 'accuracy'"
    assert results[0].seconds == 0.5


@pytest.mark.parametrize("bad_name", ["", "   "])
def test_blank_name_raises_before_block_runs(bad_name):
    results = []
    ran = []
    with pytest.raises(ValueError):
        with timed_stage(bad_name, results, clock=fake_clock(0.0, 1.0)):
            ran.append(True)
    assert ran == []
    assert results == []


def test_summarize_empty():
    assert summarize([]) == {"total_seconds": 0.0, "failed": [], "slowest": None}


def test_summarize_tie_and_multiple_failures():
    results = [
        StageResult("load-data", 2.0, True),
        StageResult("train", 5.5, False, "RuntimeError: CUDA out of memory"),
        StageResult("evaluate", 5.5, True),
        StageResult("push-model", 0.1, False, "ConnectionError: reset"),
    ]
    assert summarize(results) == {
        "total_seconds": 13.1,
        "failed": ["train", "push-model"],
        "slowest": "train",
    }
