import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class StageResult:
    # TODO: fields name, seconds, ok, error (defaults to None)
    ...


@contextmanager
def timed_stage(
    name: str,
    results: list[StageResult],
    *,
    clock: Callable[[], float] = time.perf_counter,
) -> Iterator[None]:
    ...


def summarize(results: list[StageResult]) -> dict:
    ...
