from datetime import datetime

import pytest

from solution import cron_matches, next_run, parse_field


def test_parse_field_forms():
    assert parse_field("*/15", 0, 59) == {0, 15, 30, 45}
    assert parse_field("1-5", 1, 31) == {1, 2, 3, 4, 5}
    assert parse_field("1,15,30", 0, 59) == {1, 15, 30}
    assert parse_field("10-20/5", 0, 59) == {10, 15, 20}
    assert parse_field("*", 0, 7) == set(range(8))
    assert parse_field("1-5,0", 0, 7) == {0, 1, 2, 3, 4, 5}


@pytest.mark.parametrize("text", ["", "60", "-1", "5-1", "*/0", "*/x", "abc", "1,,2", "1-"])
def test_parse_field_rejects_bad_input(text):
    with pytest.raises(ValueError):
        parse_field(text, 0, 59)


def test_weekday_schedule_sample():
    expr = "30 2 * * 1-5"
    assert cron_matches(expr, datetime(2026, 1, 5, 2, 30)) is True       # Monday
    assert cron_matches(expr, datetime(2026, 1, 5, 2, 30, 45)) is True   # seconds ignored
    assert cron_matches(expr, datetime(2026, 1, 5, 2, 31)) is False
    assert cron_matches(expr, datetime(2026, 1, 10, 2, 30)) is False     # Saturday
    assert cron_matches(expr, datetime(2026, 1, 11, 2, 30)) is False     # Sunday


def test_sunday_is_zero_and_seven():
    sunday = datetime(2026, 1, 4, 3, 0)
    assert cron_matches("0 3 * * 0", sunday) is True
    assert cron_matches("0 3 * * 7", sunday) is True
    assert cron_matches("0 3 * * 1", sunday) is False
    # the "weekends at 2am" schedule from the incident: Sat (6) and Sun (7)
    assert cron_matches("0 2 * * 6-7", datetime(2026, 1, 10, 2, 0)) is True
    assert cron_matches("0 2 * * 6-7", datetime(2026, 1, 11, 2, 0)) is True
    # month and day-of-month both have to match
    assert cron_matches("0 0 1 1 *", datetime(2026, 1, 1, 0, 0)) is True
    assert cron_matches("0 0 1 1 *", datetime(2026, 2, 1, 0, 0)) is False


@pytest.mark.parametrize(
    "expr", ["30 2 * *", "30 2 * * 1-5 extra", "0 25 * * *", "0 0 0 * *", "0 0 * 13 *", "0 0 * * 8"]
)
def test_cron_matches_rejects_bad_expressions(expr):
    with pytest.raises(ValueError):
        cron_matches(expr, datetime(2026, 1, 5, 0, 0))


def test_next_run():
    assert next_run("*/15 * * * *", datetime(2026, 1, 5, 10, 7, 30)) == datetime(2026, 1, 5, 10, 15)
    # strictly after: sitting exactly on a match moves to the next one
    assert next_run("*/15 * * * *", datetime(2026, 1, 5, 10, 15)) == datetime(2026, 1, 5, 10, 30)
    assert next_run("30 2 * * 1-5", datetime(2026, 1, 9, 3, 0)) == datetime(2026, 1, 12, 2, 30)
    assert next_run("0 0 1 1 *", datetime(2026, 6, 15, 12, 0)) == datetime(2027, 1, 1, 0, 0)
    with pytest.raises(ValueError):
        next_run("0 0 31 2 *", datetime(2026, 1, 1))
