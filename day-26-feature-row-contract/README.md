# Day 26 — Feature Row Contract
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

An upstream team keeps changing the event export that feeds your churn model's feature store: last week `age` arrived as the string `"34"`, and once `is_premium: true` slipped into a numeric column. Bad rows crash training two hours in. You want a data contract check at the door: validate each row against a schema, raise a *specific* exception for each kind of problem, and split a batch into clean rows and errors so the pipeline can keep going and report what it dropped.

## Task
Implement the exception classes and two functions in `solution.py`.

**Exceptions**
- `ValidationError` subclasses `ValueError`. Its constructor takes `(row_num, field, detail)`, stores `row_num` and `field` as attributes, and its message (`str(err)`) is `f"row {row_num}: {detail}"`.
- Three subclasses of `ValidationError`, each taking `(row_num, field, ...)` and building its own `detail`:
  - `MissingFieldError(row_num, field)` → `"row 2: missing field 'age'"`
  - `TypeMismatchError(row_num, field, expected, got)` (`expected`/`got` are types) → `"row 3: field 'age' expected int, got str"`
  - `RangeError(row_num, field, value)` → `"row 4: field 'age' out of range: 150"`

**`validate_row(row, schema, *, row_num)`** → `dict`
- `schema` maps field name → `(type, min, max)`, where `type` is `str`, `int` or `float`, and `min`/`max` are inclusive bounds or `None` for "no limit". Bounds only apply to numbers.
- Check fields in schema order and raise the **first** problem found: missing field → `MissingFieldError`; wrong type → `TypeMismatchError`; outside bounds → `RangeError`.
- `bool` is never a valid `int` or `float` (careful: `isinstance(True, int)` is `True` in Python).
- A `float` field also accepts an `int` and converts it (`12` → `12.0`).
- Return a **new** dict with only the schema's fields (extra keys dropped). Don't mutate `row`.

**`split_rows(rows, schema)`** → `tuple[list[dict], list[ValidationError]]`
- Validate every row, numbering rows from 1. Return `(clean_rows, errors)`, both in input order.
- Only catch `ValidationError`; anything else should still blow up.

### Sample
```python
schema = {
    "user_id": (str, None, None),
    "age": (int, 0, 120),
    "spend_30d": (float, 0.0, None),
}
rows = [
    {"user_id": "u1", "age": 34, "spend_30d": 12, "country": "US"},
    {"user_id": "u2", "spend_30d": 5.5},
    {"user_id": "u3", "age": "41", "spend_30d": 0.0},
    {"user_id": "u4", "age": 150, "spend_30d": 1.0},
]

clean, errors = split_rows(rows, schema)
clean
# [{"user_id": "u1", "age": 34, "spend_30d": 12.0}]
[str(e) for e in errors]
# ["row 2: missing field 'age'",
#  "row 3: field 'age' expected int, got str",
#  "row 4: field 'age' out of range: 150"]
type(errors[2]).__name__, errors[2].row_num, errors[2].field
# ("RangeError", 4, "age")
```

## Check your work
```bash
pytest -q
```

## JS → Python
Custom errors look like JS's `class RangeError extends ValidationError { constructor(...) { super(msg) } }`: in Python it's `class RangeError(ValidationError)` with `super().__init__(...)`. And `except ValidationError:` catches every subclass, so it plays the role of JS's `if (err instanceof ValidationError) ... else throw err`, without the manual re-throw.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
