# Hints (smallest nudge first)

1. Let the base class do the formatting: `ValidationError.__init__(self, row_num, field, detail)` stores the attributes and calls `super().__init__(f"row {row_num}: {detail}")`. Each subclass's `__init__` just builds its `detail` string and calls `super().__init__(row_num, field, detail)`. For a type's name, use `int.__name__` / `type(value).__name__`.

2. In `validate_row`, loop `for field, (typ, lo, hi) in schema.items():`. Check `field not in row` first. For the type check, reject bools up front (`isinstance(value, bool) and typ is not bool`), then allow `isinstance(value, typ)`, or `typ is float and isinstance(value, int)` (convert with `float(value)`). Bounds: `lo is not None and value < lo` (same for `hi`). Build the result with a fresh dict. In `split_rows`, `for n, row in enumerate(rows, start=1):` with `try: ... except ValidationError as err: errors.append(err)`.
