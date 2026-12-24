import pytest

from solution import ServeSettings, load_settings


def test_sample():
    env = {
        "SERVE_MODEL_URI": "s3://models/fraud-detector/v7",
        "SERVE_PORT": "9000",
        "SERVE_DEBUG": "yes",
        "SERVE_ALLOWED_ORIGINS": "https://ops.example.com, https://grafana.example.com,",
        "PATH": "/usr/bin",
        "OTHER_PORT": "1234",
    }
    assert load_settings(env) == ServeSettings(
        model_uri="s3://models/fraud-detector/v7",
        port=9000,
        workers=2,
        threshold=0.5,
        debug=True,
        allowed_origins=["https://ops.example.com", "https://grafana.example.com"],
    )


def test_defaults_and_blank_values():
    env = {
        "SERVE_MODEL_URI": "  gs://models/churn/v3  ",
        "SERVE_WORKERS": " 4 ",
        "SERVE_THRESHOLD": "0.75",
        "SERVE_PORT": "   ",  # blank -> default
    }
    s = load_settings(env)
    assert s.model_uri == "gs://models/churn/v3"
    assert s.workers == 4 and isinstance(s.workers, int)
    assert s.threshold == 0.75 and isinstance(s.threshold, float)
    assert s.port == 8080
    assert s.debug is False
    assert s.allowed_origins == []


@pytest.mark.parametrize("raw, expected", [
    ("true", True), ("TRUE", True), ("1", True), ("Yes", True), ("on", True),
    ("false", False), ("0", False), ("NO", False), (" off ", False),
])
def test_bool_values(raw, expected):
    s = load_settings({"SERVE_MODEL_URI": "m", "SERVE_DEBUG": raw})
    assert s.debug is expected


def test_all_problems_reported_at_once():
    env = {"SERVE_PORT": "eighty", "SERVE_DEBUG": "maybe", "SERVE_THRESHOLD": "0.9"}
    with pytest.raises(ValueError) as exc:
        load_settings(env)
    msg = str(exc.value)
    assert "SERVE_MODEL_URI" in msg
    assert "SERVE_PORT" in msg
    assert "SERVE_DEBUG" in msg
    assert "SERVE_THRESHOLD" not in msg


def test_empty_env_is_missing_required():
    with pytest.raises(ValueError, match="SERVE_MODEL_URI"):
        load_settings({})
    with pytest.raises(ValueError, match="SERVE_MODEL_URI"):
        load_settings({"SERVE_MODEL_URI": "   "})


def test_custom_prefix_and_os_environ(monkeypatch):
    monkeypatch.setenv("CANARY_MODEL_URI", "s3://models/fraud-detector/v8")
    monkeypatch.setenv("CANARY_WORKERS", "1")
    monkeypatch.setenv("SERVE_WORKERS", "99")  # different prefix: ignored
    s = load_settings(prefix="CANARY_")
    assert s.model_uri == "s3://models/fraud-detector/v8"
    assert s.workers == 1
    # and the default list isn't shared between instances
    a = load_settings({"SERVE_MODEL_URI": "a"})
    a.allowed_origins.append("x")
    assert load_settings({"SERVE_MODEL_URI": "b"}).allowed_origins == []
