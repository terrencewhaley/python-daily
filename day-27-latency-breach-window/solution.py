from collections import deque
from collections.abc import Iterable


def latency_breaches(
    samples: Iterable[float],
    *,
    window: int = 5,
    threshold_ms: float = 250.0,
) -> list[tuple[int, float]]:
    ...
