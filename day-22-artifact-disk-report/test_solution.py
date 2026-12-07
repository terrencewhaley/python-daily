from pathlib import Path

import pytest

from solution import disk_report


def make_tree(root: Path, files: dict[str, int], dirs: tuple[str, ...] = ()) -> Path:
    """Create files of the given sizes (in bytes) under root, plus any empty dirs."""
    root.mkdir(parents=True, exist_ok=True)
    for rel, size in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x" * size)
    for rel in dirs:
        (root / rel).mkdir(parents=True, exist_ok=True)
    return root


SAMPLE_FILES = {
    "NOTES": 40,
    ".DS_Store": 8,
    "run-a/model.pt": 1000,
    "run-a/train.log": 200,
    "run-a/.ipynb_checkpoints/eval.ipynb": 500,
    "run-b/ckpt/epoch-1.PT": 1000,
    "run-b/ckpt/epoch-2.pt": 1000,
    "run-b/export/model.tar.gz": 300,
}


def test_sample(tmp_path):
    root = make_tree(tmp_path / "artifacts", SAMPLE_FILES, dirs=("run-c",))
    assert disk_report(root, top_n=2) == {
        "total_bytes": 3540,
        "by_suffix": {".pt": 3000, ".log": 200, ".gz": 300, "(none)": 40},
        "largest_runs": [("run-b", 2300), ("run-a", 1200)],
    }


def test_default_top_n_includes_empty_run(tmp_path):
    root = make_tree(tmp_path / "artifacts", SAMPLE_FILES, dirs=("run-c",))
    assert disk_report(root)["largest_runs"] == [("run-b", 2300), ("run-a", 1200), ("run-c", 0)]


def test_ties_sorted_by_name_and_hidden_dirs_are_not_runs(tmp_path):
    root = make_tree(
        tmp_path / "artifacts",
        {
            "zeta/m.bin": 50,
            "alpha/m.bin": 50,
            "mid/m.bin": 70,
            ".cache/huge.bin": 9999,
            "alpha/.tmp/partial.bin": 9999,
        },
    )
    report = disk_report(root, top_n=10)
    assert report["largest_runs"] == [("mid", 70), ("alpha", 50), ("zeta", 50)]
    assert report["total_bytes"] == 170
    assert report["by_suffix"] == {".bin": 170}


def test_empty_root_and_top_n_zero(tmp_path):
    empty = make_tree(tmp_path / "empty", {})
    assert disk_report(empty) == {"total_bytes": 0, "by_suffix": {}, "largest_runs": []}

    root = make_tree(tmp_path / "artifacts", {"run-a/model.pt": 10})
    assert disk_report(root, top_n=0)["largest_runs"] == []


def test_bad_inputs(tmp_path):
    with pytest.raises(FileNotFoundError):
        disk_report(tmp_path / "does-not-exist")

    a_file = tmp_path / "artifacts.tar"
    a_file.write_bytes(b"x")
    with pytest.raises(NotADirectoryError):
        disk_report(a_file)

    root = make_tree(tmp_path / "artifacts", {"run-a/model.pt": 10})
    with pytest.raises(ValueError):
        disk_report(root, top_n=-1)
