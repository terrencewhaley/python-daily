import sys
import time

from solution import run_preflight

PY = sys.executable


def py(code, *args):
    return [PY, "-c", code, *args]


def test_sample():
    results = run_preflight({
        "python": py("print('3.12.4')"),
        "dataset": py("import sys; sys.exit('/mnt/data/fraud not mounted')"),
        "driver": ["nvidia-smi-missing"],
    })
    assert results == {
        "python": {"ok": True, "code": 0, "output": "3.12.4"},
        "dataset": {"ok": False, "code": 1, "output": "/mnt/data/fraud not mounted"},
        "driver": {"ok": False, "code": None, "output": "command not found: nvidia-smi-missing"},
    }
    assert list(results) == ["python", "dataset", "driver"]


def test_empty_checks():
    assert run_preflight({}) == {}


def test_failure_falls_back_to_stdout_and_keeps_exit_code():
    results = run_preflight({
        "cuda": py("import sys; print('  nvcc: no such toolkit  '); sys.exit(3)"),
    })
    assert results == {"cuda": {"ok": False, "code": 3, "output": "nvcc: no such toolkit"}}


def test_timeout_does_not_hang_or_stop_later_checks():
    start = time.monotonic()
    results = run_preflight(
        {
            "slow-mount": py("import time; time.sleep(10)"),
            "after": py("print('still ran')"),
        },
        timeout=0.5,
    )
    assert time.monotonic() - start < 5
    assert results["slow-mount"] == {"ok": False, "code": None, "output": "timed out after 0.5s"}
    assert results["after"] == {"ok": True, "code": 0, "output": "still ran"}


def test_args_are_not_run_through_a_shell():
    tricky = "fraud-detector v7; echo pwned"
    results = run_preflight({"echo-arg": py("import sys; print(sys.argv[1])", tricky)})
    assert results["echo-arg"] == {"ok": True, "code": 0, "output": tricky}
