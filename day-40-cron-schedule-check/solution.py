from datetime import datetime, timedelta


def parse_field(text: str, lo: int, hi: int) -> set[int]:
    ...


def cron_matches(expr: str, when: datetime) -> bool:
    ...


def next_run(expr: str, after: datetime) -> datetime:
    ...
