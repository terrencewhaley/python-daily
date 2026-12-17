from itertools import count, islice

from solution import merge_logs, version_timeline

POD_A = [
    "2026-12-16T02:00:00Z pod-a fraud-v3 200\n",
    "2026-12-16T02:00:05Z pod-a fraud-v4 500\n",
    "2026-12-16T02:00:09Z pod-a fraud-v3 200\n",
]
POD_B = [
    "2026-12-16T02:00:01Z pod-b fraud-v3 200\n",
    "2026-12-16T02:00:06Z pod-b fraud-v4 500\n",
    "2026-12-16T02:00:07Z pod-b fraud-v4 200\n",
]


def test_sample_rollback_gets_its_own_row():
    assert version_timeline(merge_logs(POD_A, POD_B)) == [
        ("fraud-v3", "2026-12-16T02:00:00Z", "2026-12-16T02:00:01Z", 2),
        ("fraud-v4", "2026-12-16T02:00:05Z", "2026-12-16T02:00:07Z", 3),
        ("fraud-v3", "2026-12-16T02:00:09Z", "2026-12-16T02:00:09Z", 1),
    ]


def test_merge_strips_lines_and_skips_blanks():
    messy = ["\n", POD_A[0], "   \n", POD_A[1], ""]
    assert list(merge_logs(messy, POD_B[:1])) == [
        "2026-12-16T02:00:00Z pod-a fraud-v3 200",
        "2026-12-16T02:00:01Z pod-b fraud-v3 200",
        "2026-12-16T02:00:05Z pod-a fraud-v4 500",
    ]


def test_same_timestamp_keeps_source_order():
    # Comparing whole lines would wrongly put pod-a first.
    late = ["2026-12-16T02:00:00Z pod-z fraud-v3 200"]
    early = ["2026-12-16T02:00:00Z pod-a fraud-v3 200"]
    assert list(merge_logs(late, early)) == late + early


def test_empty_inputs():
    assert list(merge_logs()) == []
    assert list(merge_logs([], ["\n"])) == []
    assert version_timeline([]) == []


def test_merge_is_lazy():
    def endless_log():
        for n in count():
            # Fail fast instead of hanging if the whole source is read.
            assert n < 1000, "merge_logs read too far ahead; keep it lazy"
            yield f"2026-12-16T02:{n // 60:02d}:{n % 60:02d}Z pod-c fraud-v3 200\n"

    first_three = list(islice(merge_logs(endless_log(), POD_B), 3))
    assert first_three == [
        "2026-12-16T02:00:00Z pod-c fraud-v3 200",
        "2026-12-16T02:00:01Z pod-c fraud-v3 200",
        "2026-12-16T02:00:01Z pod-b fraud-v3 200",
    ]


def test_timeline_accepts_a_one_shot_generator():
    lines = (f"2026-12-16T03:00:0{n}Z pod-a churn-v1 200" for n in range(4))
    assert version_timeline(lines) == [
        ("churn-v1", "2026-12-16T03:00:00Z", "2026-12-16T03:00:03Z", 4),
    ]
