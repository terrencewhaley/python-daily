from pathlib import Path

import pytest

from solution import expand_env, load_pipeline

HERE = Path(__file__).parent
ENV = {"REGISTRY_URL": "https://models.internal", "TRAIN_IMAGE": "ghcr.io/acme/trainer:1.8"}


def write(tmp_path, text):
    p = tmp_path / "pipeline.yaml"
    p.write_text(text)
    return p


def test_sample_pipeline():
    assert load_pipeline(HERE / "data" / "pipeline.yaml", env=ENV) == {
        "name": "fraud-retrain",
        "schedule": "0 3 * * *",
        "registry": "https://models.internal",
        "stages": [
            {"name": "extract", "image": "python:3.12-slim",
             "args": ["--since", "7d"], "gpu": False, "retries": 0},
            {"name": "train", "image": "ghcr.io/acme/trainer:1.8", "gpu": True, "retries": 2},
            {"name": "evaluate", "image": "python:3.12-slim", "gpu": False, "retries": 0},
        ],
    }


def test_expand_env_walks_nested_values_and_leaves_non_strings_alone():
    value = {
        "url": "${HOST}:${PORT}/v1",
        "tags": ["team-${TEAM:-ml}", "plain", 3, None],
        "nested": {"flag": True, "ratio": 0.5, "empty": "${EMPTY:-}"},
    }
    env = {"HOST": "http://serve", "PORT": "8080"}
    assert expand_env(value, env) == {
        "url": "http://serve:8080/v1",
        "tags": ["team-ml", "plain", 3, None],
        "nested": {"flag": True, "ratio": 0.5, "empty": ""},
    }


def test_set_variable_beats_default_and_missing_variable_raises():
    assert expand_env("${SINCE:-7d}", {"SINCE": "30d"}) == "30d"
    with pytest.raises(KeyError, match="TRAIN_IMAGE"):
        load_pipeline(HERE / "data" / "pipeline.yaml", env={"REGISTRY_URL": "x"})


@pytest.mark.parametrize("text", [
    "",                                   # empty file -> None
    "- just\n- a list\n",                 # top level isn't a mapping
    "name: broken\nstages: [unclosed\n",  # not valid YAML
])
def test_bad_files_raise_value_error(tmp_path, text):
    with pytest.raises(ValueError):
        load_pipeline(write(tmp_path, text), env={})


@pytest.mark.parametrize("text", [
    "name: p\n",                                             # no stages
    "name: p\nstages: []\n",                                 # empty stages
    "name: p\nstages:\n  - image: x\n",                      # stage without a name
    "name: p\nstages:\n  - name: a\n  - name: a\n",          # duplicate stage name
    "name: p\nstages:\n  - just-a-string\n",                 # stage isn't a mapping
])
def test_bad_stages_raise_value_error(tmp_path, text):
    with pytest.raises(ValueError):
        load_pipeline(write(tmp_path, text), env={})


def test_defaults_do_not_override_given_values(tmp_path):
    p = write(tmp_path, "name: p\nstages:\n  - name: a\n    gpu: false\n    retries: 5\n  - name: b\n")
    assert load_pipeline(p, env={})["stages"] == [
        {"name": "a", "gpu": False, "retries": 5},
        {"name": "b", "gpu": False, "retries": 0},
    ]
