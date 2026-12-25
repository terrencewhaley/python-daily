import hashlib
import json
from pathlib import Path


def sha256_file(path: Path, chunk_size: int = 65536) -> str:
    ...


def verify_bundle(root: Path, manifest_path: Path) -> dict[str, list[str]]:
    ...
