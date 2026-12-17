from collections.abc import Iterable, Iterator
from heapq import merge
from itertools import groupby


def merge_logs(*sources: Iterable[str]) -> Iterator[str]:
    ...


def version_timeline(lines: Iterable[str]) -> list[tuple[str, str, str, int]]:
    ...
