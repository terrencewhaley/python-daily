from datetime import datetime, timedelta, timezone

from solution import Incident, dedupe_alerts


def ts(hh, mm):
    return datetime(2026, 12, 4, hh, mm, tzinfo=timezone.utc)


def alert(service, name, severity, fired_at):
    return {"service": service, "alertname": name, "severity": severity, "fired_at": fired_at}


SAMPLE = [
    alert("fraud-api", "HighLatency", "warning", "2026-12-04T02:00:00+00:00"),
    alert("fraud-api", "HighLatency", "critical", "2026-12-04T02:08:00+00:00"),
    alert("fraud-api", "HighLatency", "warning", "2026-12-04T02:05:00+00:00"),
    alert("fraud-api", "HighLatency", "warning", "2026-12-04T03:30:00+00:00"),
    alert("feature-store", "StaleFeatures", "warning", "2026-12-04T01:00:00+00:00"),
    alert("feature-store", "StaleFeatures", "warning", "2026-12-04T01:10:00+00:00"),
    alert("batch-scorer", "DiskFull", "page-me-now", "2026-12-04T01:30:00+00:00"),
]


def test_incident_is_a_namedtuple():
    inc = Incident("fraud-api", "HighLatency", "critical", 3, ts(2, 0), ts(2, 8))
    assert isinstance(inc, tuple)
    assert Incident._fields == ("service", "alertname", "severity", "count", "first", "last")
    assert inc.count == 3 and inc[2] == "critical"


def test_sample():
    assert dedupe_alerts(SAMPLE) == [
        Incident("fraud-api", "HighLatency", "critical", 3, ts(2, 0), ts(2, 8)),
        Incident("feature-store", "StaleFeatures", "warning", 2, ts(1, 0), ts(1, 10)),
        Incident("fraud-api", "HighLatency", "warning", 1, ts(3, 30), ts(3, 30)),
    ]


def test_window_boundary_and_chaining():
    alerts = [
        alert("ranker", "PodRestart", "info", "2026-12-04T04:00:00+00:00"),
        alert("ranker", "PodRestart", "info", "2026-12-04T04:05:00+00:00"),  # exactly 5 min: joins
        alert("ranker", "PodRestart", "info", "2026-12-04T04:10:00+00:00"),  # 5 min after *last*: joins
        alert("ranker", "PodRestart", "info", "2026-12-04T04:15:01+00:00"),  # 5m01s: new incident
    ]
    assert dedupe_alerts(alerts, window=timedelta(minutes=5)) == [
        Incident("ranker", "PodRestart", "info", 3, ts(4, 0), ts(4, 10)),
        Incident("ranker", "PodRestart", "info", 1,
                 datetime(2026, 12, 4, 4, 15, 1, tzinfo=timezone.utc),
                 datetime(2026, 12, 4, 4, 15, 1, tzinfo=timezone.utc)),
    ]


def test_same_alertname_on_different_services_stays_separate():
    alerts = [
        alert("fraud-api", "HighCPU", "warning", "2026-12-04T05:00:00+00:00"),
        alert("churn-api", "HighCPU", "warning", "2026-12-04T05:01:00+00:00"),
    ]
    result = dedupe_alerts(alerts)
    # Same severity and count, so the earlier `first` wins the tie.
    assert [(i.service, i.count) for i in result] == [("fraud-api", 1), ("churn-api", 1)]


def test_bad_alerts_are_skipped():
    alerts = [
        alert("fraud-api", "HighLatency", "warning", "not-a-date"),
        alert("fraud-api", "HighLatency", "warning", ""),
        {"service": "fraud-api", "alertname": "HighLatency", "severity": "warning"},
        {"alertname": "HighLatency", "severity": "warning", "fired_at": "2026-12-04T06:00:00+00:00"},
        alert("", "HighLatency", "warning", "2026-12-04T06:00:00+00:00"),
        alert("fraud-api", "HighLatency", "CRITICAL!!", "2026-12-04T06:00:00+00:00"),
        alert("fraud-api", "HighLatency", "info", "2026-12-04T06:00:00+00:00"),
    ]
    assert dedupe_alerts(alerts) == [
        Incident("fraud-api", "HighLatency", "info", 1, ts(6, 0), ts(6, 0)),
    ]


def test_empty_input():
    assert dedupe_alerts([]) == []
    assert dedupe_alerts([alert("x", "y", "nope", "2026-12-04T06:00:00+00:00")]) == []
