import xml.etree.ElementTree as ET
from pathlib import Path


def load_junit(path: Path | str) -> dict[str, str]:
    ...


def triage_runs(paths: list[Path | str]) -> dict[str, list[str]]:
    ...
