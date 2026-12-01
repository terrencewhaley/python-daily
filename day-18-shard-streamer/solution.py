import json
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")


def iter_records(root: Path) -> Iterator[dict]:
    ...


def batched(items: Iterable[T], size: int) -> Iterator[list[T]]:
    ...
