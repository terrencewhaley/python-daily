import json

import pytest

from solution import atomic_write, promote


def test_sample_promotions_track_previous(tmp_path):
    pointer = tmp_path / "models" / "production.json"  # folder doesn't exist yet
    assert promote(pointer, "v7") == {"current": "v7", "previous": None}
    assert promote(pointer, " v8\n") == {"current": "v8", "previous": "v7"}
    assert json.loads(pointer.read_text()) == {"current": "v8", "previous": "v7"}
    assert [p.name for p in pointer.parent.iterdir()] == ["production.json"]


def test_promoting_current_version_does_not_rewrite(tmp_path):
    pointer = tmp_path / "production.json"
    original = '{"current":   "v8", "previous": "v7"}'  # odd spacing on purpose
    pointer.write_text(original)
    assert promote(pointer, "v8") == {"current": "v8", "previous": "v7"}
    assert pointer.read_text() == original


def test_readers_see_old_content_until_block_ends(tmp_path):
    path = tmp_path / "production.json"
    path.write_text("old")
    with atomic_write(path) as f:
        f.write("new é")
        f.flush()
        assert path.read_text() == "old"
        assert (tmp_path / ".production.json.tmp").exists()
    assert path.read_text(encoding="utf-8") == "new é"
    assert [p.name for p in tmp_path.iterdir()] == ["production.json"]


def test_crash_keeps_old_file_and_cleans_up(tmp_path):
    path = tmp_path / "production.json"
    path.write_text("old")
    with pytest.raises(RuntimeError, match="deploy job killed"):
        with atomic_write(path) as f:
            f.write('{"curr')
            raise RuntimeError("deploy job killed")
    assert path.read_text() == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["production.json"]


def test_crash_on_first_write_leaves_nothing_behind(tmp_path):
    path = tmp_path / "production.json"
    with pytest.raises(KeyError):
        with atomic_write(path) as f:
            f.write("partial")
            raise KeyError("version")
    assert list(tmp_path.iterdir()) == []


def test_blank_version_raises_and_leaves_file_alone(tmp_path):
    pointer = tmp_path / "production.json"
    with pytest.raises(ValueError):
        promote(pointer, "   ")
    assert not pointer.exists()
