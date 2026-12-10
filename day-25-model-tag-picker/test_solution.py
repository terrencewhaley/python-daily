import pytest

from solution import latest_versions, parse_tag

SAMPLE = [
    "fraud-detector-v1.9.3",
    "fraud-detector-v1.10.0",
    "fraud-detector-v2.0.0-rc1",
    "churn-model-v0.4.1",
    "churn-model-v0.4.1-rc2",
    "churn-model-v0.12.0-rc10",
    "not-a-tag",
]


def test_parse_tag_final_and_rc():
    assert parse_tag("fraud-detector-v1.10.0") == ("fraud-detector", (1, 10, 0), None)
    assert parse_tag("  churn-model2-v0.12.0-rc10\n") == ("churn-model2", (0, 12, 0), 10)


@pytest.mark.parametrize(
    "bad",
    ["", "not-a-tag", "fraud-v1.2", "Fraud-v1.0.0", "fraud-v1.0.0-beta",
     "fraud--x-v1.0.0", "-fraud-v1.0.0", "fraud-v1.0.0-rc", "fraud-v1.0.0x"],
)
def test_parse_tag_rejects_bad_tags(bad):
    with pytest.raises(ValueError):
        parse_tag(bad)


def test_latest_stable_compares_numerically():
    assert latest_versions(SAMPLE) == {
        "fraud-detector": "fraud-detector-v1.10.0",
        "churn-model": "churn-model-v0.4.1",
    }


def test_latest_with_release_candidates():
    assert latest_versions(SAMPLE, include_rc=True) == {
        "fraud-detector": "fraud-detector-v2.0.0-rc1",
        "churn-model": "churn-model-v0.12.0-rc10",
    }


def test_rc_ordering_against_final_and_each_other():
    tags = ["ranker-v2.0.0-rc9", "ranker-v2.0.0", "ranker-v2.0.0-rc10", "ranker-v1.99.99"]
    assert latest_versions(tags, include_rc=True) == {"ranker": "ranker-v2.0.0"}
    assert latest_versions(tags[:1] + tags[2:], include_rc=True) == {"ranker": "ranker-v2.0.0-rc10"}
    # only RCs and include_rc=False -> model is absent
    assert latest_versions(["ranker-v3.0.0-rc1"]) == {}


def test_empty_invalid_and_whitespace():
    assert latest_versions([]) == {}
    assert latest_versions(["garbage", "", "x-v1"]) == {}
    assert latest_versions(["  eta-model-v1.0.0  ", "eta-model-v0.9.9"]) == {"eta-model": "eta-model-v1.0.0"}
