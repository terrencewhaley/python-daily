from collections.abc import Sequence


class PromotionError(Exception):
    ...


class MissingMetricError(PromotionError):
    def __init__(self, metric: str) -> None:
        ...


class RegressionError(PromotionError):
    def __init__(self, metric: str, baseline: float, candidate: float) -> None:
        ...


def check_promotion(
    candidate: dict,
    baseline: dict,
    *,
    required: Sequence[str] = ("accuracy", "latency_p95_ms"),
    tolerance: float = 0.02,
) -> None:
    ...


def gate_all(runs: dict[str, dict], baseline: dict, **kwargs) -> dict[str, str]:
    ...
