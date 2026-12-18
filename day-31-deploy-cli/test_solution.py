import json

import pytest

from solution import build_parser, main


def run(capsys, argv):
    code = main(argv)
    out = capsys.readouterr().out
    return code, json.loads(out)


def test_sample_plan(capsys):
    code, plan = run(capsys, [
        "fraud-detector", "v7", "--env", "staging", "--replicas", "3",
        "--label", "team=risk", "--label", "tier=gold", "--dry-run",
    ])
    assert code == 0
    assert plan == {
        "model": "fraud-detector",
        "version": "v7",
        "env": "staging",
        "replicas": 3,
        "labels": {"team": "risk", "tier": "gold"},
        "dry_run": True,
    }


def test_defaults(capsys):
    code, plan = run(capsys, ["churn-model", "v2"])
    assert code == 0
    assert plan == {
        "model": "churn-model",
        "version": "v2",
        "env": "dev",
        "replicas": 1,
        "labels": {},
        "dry_run": False,
    }


def test_parser_converts_types():
    args = build_parser().parse_args(["m", "v1", "--replicas", "4", "--label", "url=a=b"])
    assert args.replicas == 4
    assert isinstance(args.replicas, int)
    assert args.dry_run is False


def test_label_splits_on_first_equals(capsys):
    _, plan = run(capsys, ["m", "v1", "--label", "query=a=b"])
    assert plan["labels"] == {"query": "a=b"}


@pytest.mark.parametrize("bad_argv", [
    ["fraud-detector"],                                 # missing version
    ["fraud-detector", "v7", "--env", "qa"],             # unknown env
    ["fraud-detector", "v7", "--replicas", "three"],     # not an int
    ["fraud-detector", "v7", "--label", "team"],         # label without =
])
def test_bad_input_exits_2(bad_argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(bad_argv)
    assert exc.value.code == 2
    assert capsys.readouterr().out == ""


def test_prod_needs_two_replicas(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["fraud-detector", "v7", "--env", "prod"])
    assert exc.value.code == 2
    assert "replicas" in capsys.readouterr().err

    code, plan = run(capsys, ["fraud-detector", "v7", "--env", "prod", "--replicas", "2"])
    assert code == 0
    assert plan["env"] == "prod"
