import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO


@contextmanager
def atomic_write(path: Path) -> Iterator[TextIO]:
    ...


def promote(pointer: Path, version: str) -> dict[str, str | None]:
    ...
