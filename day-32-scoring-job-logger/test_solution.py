import io
import logging

import pytest

from solution import score_batch, setup_logger

ROWS = [
    {"id": "tx-1", "prob": 0.91},
    {"id": "tx-2", "prob": 0.12},
    {"id": "tx-3", "prob": None},
    {"id": "tx-4", "prob": 0.5},
]


def run(name, env, rows=ROWS):
    buf = io.StringIO()
    log = setup_logger(name, env=env, stream=buf)
    flagged = score_batch(rows, log)
    return flagged, buf.getvalue().splitlines()


def test_sample_at_info_level():
    flagged, lines = run("fraud-scorer", {"LOG_LEVEL": "info"})
    assert flagged == 2
    assert lines == [
        "WARNING fraud-scorer: skipping row tx-3: bad prob None",
        "INFO fraud-scorer: scored 3 rows, flagged 2, skipped 1",
    ]


def test_debug_level_shows_every_row():
    rows = ROWS + [{"id": "tx-5", "prob": "high"}, {"id": "tx-6"}]
    flagged, lines = run("scorer-debug", {"LOG_LEVEL": "Debug"}, rows)
    assert flagged == 2
    assert lines == [
        "DEBUG scorer-debug: row tx-1 prob=0.91",
        "DEBUG scorer-debug: row tx-2 prob=0.12",
        "WARNING scorer-debug: skipping row tx-3: bad prob None",
        "DEBUG scorer-debug: row tx-4 prob=0.50",
        "WARNING scorer-debug: skipping row tx-5: bad prob 'high'",
        "WARNING scorer-debug: skipping row tx-6: bad prob None",
        "INFO scorer-debug: scored 3 rows, flagged 2, skipped 3",
    ]


def test_warning_level_hides_info_and_missing_var_defaults_to_info():
    _, lines = run("scorer-warn", {"LOG_LEVEL": "WARNING"})
    assert lines == ["WARNING scorer-warn: skipping row tx-3: bad prob None"]

    log = setup_logger("scorer-default", env={}, stream=io.StringIO())
    assert log.level == logging.INFO


def test_bad_level_raises_value_error():
    with pytest.raises(ValueError, match="LOUD"):
        setup_logger("scorer-bad", env={"LOG_LEVEL": "LOUD"}, stream=io.StringIO())


def test_setup_twice_does_not_duplicate_lines():
    setup_logger("scorer-twice", env={"LOG_LEVEL": "info"}, stream=io.StringIO())
    buf = io.StringIO()
    log = setup_logger("scorer-twice", env={"LOG_LEVEL": "info"}, stream=buf)
    log.info("hello")
    assert buf.getvalue() == "INFO scorer-twice: hello\n"
    assert len(log.handlers) == 1
    assert log.propagate is False


def test_empty_batch():
    flagged, lines = run("scorer-empty", {"LOG_LEVEL": "info"}, [])
    assert flagged == 0
    assert lines == ["INFO scorer-empty: scored 0 rows, flagged 0, skipped 0"]
