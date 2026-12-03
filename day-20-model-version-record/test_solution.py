import dataclasses

import pytest

from solution import ModelVersion, latest_by_name


def test_from_dict_sample():
    entry = {
        "name": "fraud-detector",
        "version": "v7",
        "stage": "production",
        "metrics": {"auc": 0.94},
        "created_by": "ci-bot",
    }
    mv = ModelVersion.from_dict(entry)
    assert dataclasses.is_dataclass(mv)
    assert mv == ModelVersion("fraud-detector", 7, "production", {"auc": 0.94})
    assert mv.version == 7 and isinstance(mv.version, int)
    assert mv.ref == "fraud-detector:v7"


@pytest.mark.parametrize("raw", [7, "7", "v7"])
def test_from_dict_version_formats_and_defaults(raw):
    mv = ModelVersion.from_dict({"name": "churn", "version": raw, "owner": "ml-platform"})
    assert mv == ModelVersion("churn", 7)
    assert mv.stage == "staging"
    assert mv.metrics == {}


def test_metrics_default_is_not_shared():
    a = ModelVersion("churn", 1)
    b = ModelVersion("churn", 2)
    a.metrics["auc"] = 0.81
    assert b.metrics == {}
    assert [f.name for f in dataclasses.fields(ModelVersion)] == [
        "name", "version", "stage", "metrics"
    ]


def test_validation_errors():
    with pytest.raises(ValueError):
        ModelVersion("churn", 3, "prod")  # typo'd stage
    with pytest.raises(ValueError):
        ModelVersion("churn", 0)
    with pytest.raises(ValueError):
        ModelVersion.from_dict({"name": "churn", "version": "v0"})
    with pytest.raises(KeyError):
        ModelVersion.from_dict({"name": "churn"})


def test_latest_by_name_sample():
    versions = [
        ModelVersion("fraud-detector", 7, "production"),
        ModelVersion("fraud-detector", 8),
        ModelVersion("churn", 3),
        ModelVersion("churn", 4, "archived"),
    ]
    assert latest_by_name(versions) == {
        "fraud-detector": ModelVersion("fraud-detector", 8),
        "churn": ModelVersion("churn", 3),
    }


def test_latest_by_name_edge_cases():
    assert latest_by_name([]) == {}
    # Order doesn't matter, and a name with only archived versions disappears.
    versions = [
        ModelVersion("ranker", 12),
        ModelVersion("ranker", 2),
        ModelVersion("ranker", 10, "production"),
        ModelVersion("old-model", 5, "archived"),
    ]
    assert latest_by_name(versions) == {"ranker": ModelVersion("ranker", 12)}
