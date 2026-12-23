import pytest

from solution import next_version, parse_commit


def test_sample():
    subjects = [
        "fix: handle empty score column",
        "feat(batch): add parquet output",
        "docs: update README",
        "Merge branch 'main' into release",
    ]
    assert next_version("v1.4.2", subjects) == "v1.5.0"


@pytest.mark.parametrize("subject, expected", [
    ("feat(batch): add parquet output", ("feat", False)),
    ("fix: handle empty score column", ("fix", False)),
    ("refactor(api)!: drop the v1 /predict route", ("refactor", True)),
    ("perf!: switch to onnxruntime", ("perf", True)),
])
def test_parse_commit(subject, expected):
    assert parse_commit(subject) == expected


def test_parse_commit_rejects_bad_shapes():
    assert parse_commit("docs: ok") == ("docs", False)  # sanity: valid still parses
    bad = [
        "Merge branch 'main' into release",
        "Fix: typo",
        "feat:no space",
        "feat: ",
        "feat(): empty scope",
        "feat(a(b)): nested scope",
        "",
    ]
    assert [parse_commit(s) for s in bad] == [None] * len(bad)


def test_bump_priority_and_reset():
    assert next_version("1.4.2", ["fix: a", "perf: b"]) == "1.4.3"
    assert next_version("1.4.2", ["feat: a", "feat: b", "fix: c"]) == "1.5.0"
    assert next_version("1.4.2", ["fix: a", "feat(api)!: b"]) == "2.0.0"
    assert next_version("0.9.9", ["chore!: drop python 3.9"]) == "1.0.0"
    # numbers compare as ints, not strings
    assert next_version("v1.9.19", ["fix: a"]) == "v1.9.20"


def test_no_release():
    assert next_version("v2.0.0", []) == "v2.0.0"
    assert next_version("2.0.0", ["docs: x", "ci: y", "WIP"]) == "2.0.0"


@pytest.mark.parametrize("bad", ["1.2", "1.2.x", "", "v1.2.3-rc1", "V1.2.3", "1.2.3.4", "-1.2.3"])
def test_bad_version_raises(bad):
    with pytest.raises(ValueError):
        next_version(bad, ["feat: a"])
