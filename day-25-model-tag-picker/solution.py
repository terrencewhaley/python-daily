import re


def parse_tag(tag: str) -> tuple[str, tuple[int, int, int], int | None]:
    ...


def latest_versions(tags: list[str], *, include_rc: bool = False) -> dict[str, str]:
    ...
