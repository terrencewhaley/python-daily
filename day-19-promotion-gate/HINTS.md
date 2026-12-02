# Hints (smallest nudge first)

1. A custom exception is just a class. In `__init__`, save what you need on `self` (`self.metric = metric`), then call `super().__init__(f"...")` with the message: that's what `str(err)` prints. For "absent or `None`", `candidate.get(metric)` returns `None` in both cases.

2. Convert with `try: value = float(raw)` / `except (TypeError, ValueError) as exc: raise MissingMetricError(metric) from exc`. Pick the comparison with `if metric.endswith("_ms"):`. In `gate_all`, loop with `for run_id, report in runs.items():`, and wrap only the `check_promotion` call in `try` / `except PromotionError as err:`; put `results[run_id] = "promote"` in an `else:` block on the `try`.
