import json
from pathlib import Path

import pytest

from solution import LockHeld, acquire_lock, release_lock

OWNER_A = "sched-a:retrain-0412"
OWNER_B = "sched-b:retrain-0413"


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def test_acquire_creates_dirs_and_release_removes(tmp_path):
    lock = tmp_path / "run" / "ml" / "retrain.lock"
    info = acquire_lock(lock, OWNER_A, now=1000.0)
    assert info == {"owner": OWNER_A, "acquired_at": 1000.0}
    assert read(lock) == info
    assert release_lock(lock, OWNER_A) is True
    assert not lock.exists()


def test_live_lock_blocks_second_run(tmp_path):
    lock = tmp_path / "retrain.lock"
    acquire_lock(lock, OWNER_A, now=1000.0)
    before = lock.read_text()
    with pytest.raises(LockHeld, match=OWNER_A):
        acquire_lock(lock, OWNER_B, now=1060.0)
    assert lock.read_text() == before


@pytest.mark.parametrize(
    "now, taken_over",
    [(4599.9, False), (4600.0, True), (9000.0, True)],
)
def test_stale_boundary(tmp_path, now, taken_over):
    lock = tmp_path / "retrain.lock"
    lock.write_text(json.dumps({"owner": "sched-a:retrain-0399", "acquired_at": 1000}))
    if taken_over:
        assert acquire_lock(lock, OWNER_B, now=now, stale_after=3600.0) == {
            "owner": OWNER_B,
            "acquired_at": now,
        }
        assert read(lock)["owner"] == OWNER_B
    else:
        with pytest.raises(LockHeld, match="sched-a:retrain-0399"):
            acquire_lock(lock, OWNER_B, now=now, stale_after=3600.0)


@pytest.mark.parametrize(
    "junk",
    ["{oops", "", '["sched-a", 1000]', '{"owner": 7, "acquired_at": 1000}',
     '{"owner": "sched-a", "acquired_at": "yesterday"}'],
)
def test_broken_lock_file_is_taken_over(tmp_path, junk):
    lock = tmp_path / "retrain.lock"
    lock.write_text(junk)
    assert acquire_lock(lock, OWNER_B, now=10.0) == {"owner": OWNER_B, "acquired_at": 10.0}
    assert read(lock) == {"owner": OWNER_B, "acquired_at": 10.0}


def test_release_only_your_own_lock(tmp_path):
    lock = tmp_path / "retrain.lock"
    assert release_lock(lock, OWNER_A) is False  # nothing there
    acquire_lock(lock, OWNER_A, now=1000.0)
    assert release_lock(lock, OWNER_B) is False
    assert read(lock)["owner"] == OWNER_A
    lock.write_text("{oops")
    assert release_lock(lock, OWNER_A) is False
    assert lock.exists()


@pytest.mark.parametrize("owner", ["", "   "])
def test_blank_owner_rejected(tmp_path, owner):
    lock = tmp_path / "locks" / "retrain.lock"
    with pytest.raises(ValueError):
        acquire_lock(lock, owner, now=1.0)
    assert not lock.exists()
