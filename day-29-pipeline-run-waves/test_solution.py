import copy
from graphlib import CycleError

import pytest

from solution import plan_waves, wall_clock_minutes

STAGES = {
    "evaluate": ["train_nn", "train_xgb"],
    "train_xgb": ["build_features"],
    "train_nn": ["build_features"],
    "build_features": ["validate_events", "ingest_labels"],
    "validate_events": ["ingest_events"],
    "ingest_labels": [],
    "ingest_events": [],
}
WAVES = [
    ["ingest_events", "ingest_labels"],
    ["validate_events"],
    ["build_features"],
    ["train_nn", "train_xgb"],
    ["evaluate"],
]


def test_sample_plan_without_mutating_input():
    stages = copy.deepcopy(STAGES)
    assert plan_waves(stages) == WAVES
    assert stages == STAGES


def test_sample_wall_clock_uses_slowest_stage_per_wave():
    minutes = {
        "ingest_events": 10, "ingest_labels": 4, "validate_events": 3,
        "build_features": 20, "train_nn": 45, "train_xgb": 15, "evaluate": 5,
    }
    assert wall_clock_minutes(WAVES, minutes) == 83


def test_empty_pipeline():
    assert plan_waves({}) == []
    assert wall_clock_minutes([], {}) == 0


def test_stage_waits_for_its_slowest_dependency_chain():
    # "report" depends on both wave 1 and wave 2, so it lands in wave 3.
    stages = {"report": ["a", "b"], "b": ["a"], "a": [], "solo": []}
    assert plan_waves(stages) == [["a", "solo"], ["b"], ["report"]]


def test_unknown_dependency_is_named_in_the_error():
    stages = {"features": [], "train": ["featuers"]}
    with pytest.raises(ValueError, match="featuers"):
        plan_waves(stages)


@pytest.mark.parametrize(
    "stages",
    [
        {"a": ["a"]},
        {"ingest": [], "train": ["ingest", "evaluate"], "evaluate": ["train"]},
    ],
)
def test_cycle_raises_cycle_error(stages):
    with pytest.raises(CycleError):
        plan_waves(stages)
