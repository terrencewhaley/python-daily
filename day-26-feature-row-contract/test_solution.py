import pytest

from solution import (
    MissingFieldError,
    RangeError,
    TypeMismatchError,
    ValidationError,
    split_rows,
    validate_row,
)

SCHEMA = {
    "user_id": (str, None, None),
    "age": (int, 0, 120),
    "spend_30d": (float, 0.0, None),
}

SAMPLE = [
    {"user_id": "u1", "age": 34, "spend_30d": 12, "country": "US"},
    {"user_id": "u2", "spend_30d": 5.5},
    {"user_id": "u3", "age": "41", "spend_30d": 0.0},
    {"user_id": "u4", "age": 150, "spend_30d": 1.0},
]


def test_sample_split():
    clean, errors = split_rows(SAMPLE, SCHEMA)
    assert clean == [{"user_id": "u1", "age": 34, "spend_30d": 12.0}]
    assert isinstance(clean[0]["spend_30d"], float)
    assert [str(e) for e in errors] == [
        "row 2: missing field 'age'",
        "row 3: field 'age' expected int, got str",
        "row 4: field 'age' out of range: 150",
    ]
    assert [type(e) for e in errors] == [MissingFieldError, TypeMismatchError, RangeError]
    assert [(e.row_num, e.field) for e in errors] == [(2, "age"), (3, "age"), (4, "age")]


def test_exception_hierarchy():
    for cls in (MissingFieldError, TypeMismatchError, RangeError):
        assert issubclass(cls, ValidationError)
    assert issubclass(ValidationError, ValueError)
    with pytest.raises(ValueError, match=r"^row 7: missing field 'user_id'$"):
        validate_row({"age": 3, "spend_30d": 1.0}, SCHEMA, row_num=7)


def test_returns_new_dict_and_does_not_mutate():
    row = {"user_id": "u9", "age": 0, "spend_30d": 3, "extra": [1, 2]}
    before = dict(row)
    out = validate_row(row, SCHEMA, row_num=1)
    assert out == {"user_id": "u9", "age": 0, "spend_30d": 3.0}
    assert row == before
    assert out is not row


@pytest.mark.parametrize(
    "field, value, expected, got",
    [("age", True, "int", "bool"), ("spend_30d", False, "float", "bool"),
     ("age", 34.0, "int", "float"), ("user_id", 42, "str", "int")],
)
def test_type_mismatches_including_bools(field, value, expected, got):
    row = {"user_id": "u1", "age": 34, "spend_30d": 1.0, field: value}
    with pytest.raises(TypeMismatchError) as exc:
        validate_row(row, SCHEMA, row_num=5)
    assert str(exc.value) == f"row 5: field '{field}' expected {expected}, got {got}"
    assert exc.value.field == field


def test_bounds_inclusive_and_open_ended():
    ok = validate_row({"user_id": "x", "age": 120, "spend_30d": 1e9}, SCHEMA, row_num=1)
    assert ok["age"] == 120
    assert validate_row({"user_id": "x", "age": 0, "spend_30d": 0}, SCHEMA, row_num=1)["age"] == 0
    with pytest.raises(RangeError, match=r"^row 2: field 'spend_30d' out of range: -0.01$"):
        validate_row({"user_id": "x", "age": 5, "spend_30d": -0.01}, SCHEMA, row_num=2)
    with pytest.raises(RangeError, match=r"out of range: -1$"):
        validate_row({"user_id": "x", "age": -1, "spend_30d": 1.0}, SCHEMA, row_num=2)


def test_first_problem_in_schema_order_and_empty_batch():
    row = {"age": "old", "spend_30d": -5}  # user_id missing comes first
    with pytest.raises(MissingFieldError) as exc:
        validate_row(row, SCHEMA, row_num=1)
    assert exc.value.field == "user_id"
    assert split_rows([], SCHEMA) == ([], [])


def test_only_validation_errors_are_caught():
    with pytest.raises((TypeError, AttributeError)):
        split_rows([{"user_id": "u1", "age": 1, "spend_30d": 1.0}, None], SCHEMA)
