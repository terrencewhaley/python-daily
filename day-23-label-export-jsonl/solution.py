import csv
import json
from pathlib import Path


def export_to_jsonl(src: Path, dest: Path, *, min_confidence: float = 0.5) -> dict[str, int]:
    ...
