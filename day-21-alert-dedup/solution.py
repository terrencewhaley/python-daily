from collections import defaultdict
from datetime import datetime, timedelta
from typing import NamedTuple

SEVERITY_RANK = {"info": 0, "warning": 1, "critical": 2}


# TODO: make this a NamedTuple with fields:
#   service: str, alertname: str, severity: str, count: int, first: datetime, last: datetime
class Incident:
    ...


def dedupe_alerts(
    alerts: list[dict], *, window: timedelta = timedelta(minutes=10)
) -> list[Incident]:
    ...
