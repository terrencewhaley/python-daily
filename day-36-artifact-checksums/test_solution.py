import json
from pathlib import Path

import pytest

from solution import sha256_file, verify_bundle

EMPTY = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
ABC = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
WEIGHTS = "e722eef81d91d1d5bf76c5c0f3ead81d20ba3a269b315e47bb61f916c79e8e3e"
HELLO = "5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03"


def write(root: Path, rel: str, data: bytes) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return p


def write_manifest(path: Path, files: dict) -> Path:
    path.write_text(json.dumps({"model": "fraud-detector", "version": "v7", "files": files}))
    return path


def test_sha256_file_known_values_and_small_chunks(tmp_path):
    empty = write(tmp_path, "empty.bin", b"")
    abc = write(tmp_path, "abc.bin", b"abc")
    assert sha256_file(empty) == EMPTY
    assert sha256_file(abc) == ABC
    # a tiny chunk size must give the same answer as one big read
    assert sha256_file(abc, chunk_size=1) == ABC
    big = write(tmp_path, "weights.onnx", b"ONNX-weights-v7")
    assert sha256_file(big, chunk_size=4) == WEIGHTS


def test_sample_bundle(tmp_path):
    root = tmp_path / "bundle"
    write(root, "model.onnx", b"ONNX-weights-v7")
    write(root, "tokenizer/vocab.txt", b"tampered")
    write(root, "notes.txt", b"hello\n")
    manifest = write_manifest(root / "manifest.json", {
        "model.onnx": WEIGHTS,
        "tokenizer/vocab.txt": HELLO,
        "config/labels.json": EMPTY,
    })
    assert verify_bundle(root, manifest) == {
        "ok": ["model.onnx"],
        "mismatched": ["tokenizer/vocab.txt"],
        "missing": ["config/labels.json"],
        "unexpected": ["notes.txt"],
    }


def test_clean_bundle_uppercase_hex_and_sorted(tmp_path):
    root = tmp_path / "bundle"
    write(root, "z/last.txt", b"abc")
    write(root, "a.bin", b"")
    write(root, "model.onnx", b"ONNX-weights-v7")
    manifest = write_manifest(root / "manifest.json", {
        "z/last.txt": ABC.upper(),
        "model.onnx": WEIGHTS,
        "a.bin": EMPTY,
    })
    assert verify_bundle(root, manifest) == {
        "ok": ["a.bin", "model.onnx", "z/last.txt"],
        "mismatched": [],
        "missing": [],
        "unexpected": [],
    }


def test_manifest_outside_root_and_folder_named_like_a_file(tmp_path):
    root = tmp_path / "bundle"
    write(root, "deep/nested/extra.log", b"x")
    (root / "model.onnx").mkdir()  # a folder, not the file: counts as missing
    manifest = write_manifest(tmp_path / "manifest.json", {"model.onnx": WEIGHTS})
    assert verify_bundle(root, manifest) == {
        "ok": [],
        "mismatched": [],
        "missing": ["model.onnx"],
        "unexpected": ["deep/nested/extra.log"],
    }


@pytest.mark.parametrize("text", [
    "{not json",
    json.dumps({"model": "fraud-detector"}),
    json.dumps({"files": ["model.onnx"]}),
])
def test_bad_manifest_raises_value_error(tmp_path, text):
    root = tmp_path / "bundle"
    root.mkdir()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(text)
    with pytest.raises(ValueError):
        verify_bundle(root, manifest)


def test_missing_or_non_folder_root_raises(tmp_path):
    manifest = write_manifest(tmp_path / "manifest.json", {})
    with pytest.raises(FileNotFoundError):
        verify_bundle(tmp_path / "nope", manifest)
    with pytest.raises(FileNotFoundError):
        verify_bundle(manifest, manifest)  # a file, not a folder
