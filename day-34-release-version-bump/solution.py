import re


def parse_commit(subject: str) -> tuple[str, bool] | None:
    ...


def next_version(current: str, subjects: list[str]) -> str:
    ...
