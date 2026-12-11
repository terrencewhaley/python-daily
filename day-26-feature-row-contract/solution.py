class ValidationError(ValueError):
    ...


class MissingFieldError(ValidationError):
    ...


class TypeMismatchError(ValidationError):
    ...


class RangeError(ValidationError):
    ...


Schema = dict[str, tuple[type, float | None, float | None]]


def validate_row(row: dict, schema: Schema, *, row_num: int) -> dict:
    ...


def split_rows(rows: list[dict], schema: Schema) -> tuple[list[dict], list[ValidationError]]:
    ...
