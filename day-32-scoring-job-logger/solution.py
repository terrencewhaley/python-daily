import logging
import os
from collections.abc import Mapping
from typing import TextIO


def setup_logger(
    name: str,
    env: Mapping[str, str] | None = None,
    stream: TextIO | None = None,
) -> logging.Logger:
    ...


def score_batch(rows: list[dict], logger: logging.Logger) -> int:
    ...
