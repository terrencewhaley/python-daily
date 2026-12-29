import re
import tomllib
from pathlib import Path


def lint_pyproject(path: Path) -> list[str]:
    ...


def wheel_filename(name: str, version: str) -> str:
    ...
