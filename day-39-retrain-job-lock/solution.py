import json
from pathlib import Path


class LockHeld(Exception):
    """Raised when another run holds a live lock."""


def acquire_lock(
    path: Path, owner: str, *, now: float, stale_after: float = 3600.0
) -> dict:
    ...


def release_lock(path: Path, owner: str) -> bool:
    ...
