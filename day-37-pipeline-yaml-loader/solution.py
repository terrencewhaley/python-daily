import os
import re
from pathlib import Path
from typing import Any

import yaml


def expand_env(value: Any, env: dict[str, str]) -> Any:
    ...


def load_pipeline(path: Path, env: dict[str, str] | None = None) -> dict[str, Any]:
    ...
