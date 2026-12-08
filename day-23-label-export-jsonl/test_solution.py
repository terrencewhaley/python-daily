import json
from pathlib import Path

from solution import export_to_jsonl

HERE = Path(__file__).parent
SAMPLE = HERE / "labels_export.csv"
HEADER = "image_id,label,confidence,notes\n"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def write_csv(path: Path, body: str) -> Path:
    path.write_text(HEADER + body)
    return path


def test_sample_counts(tmp_path):
    dest = tmp_path / "labels.jsonl"
    assert export_to_jsonl(SAMPLE, dest) == {"written": 3, "skipped": 3}


def test_sample_records_handle_quoted_commas_and_quotes(tmp_path):
    dest = tmp_path / "labels.jsonl"
    export_to_jsonl(SAMPLE, dest)
    assert read_jsonl(dest) == [
        {"image_id": "img_0001", "label": "cat", "confidence": 0.92, "notes": "clear shot"},
        {"image_id": "img_0002", "label": "dog", "confidence": 0.81, "notes": "two dogs, one partially hidden"},
        {"image_id": "img_0006", "label": "bird", "confidence": 0.5, "notes": 'says "maybe hawk", backlit'},
    ]


def test_exact_line_format_and_key_order(tmp_path):
    src = write_csv(tmp_path / "in.csv", "a1, Truck ,0.7,ok\n")
    dest = tmp_path / "out.jsonl"
    export_to_jsonl(src, dest)
    assert dest.read_text() == (
        '{"image_id": "a1", "label": "truck", "confidence": 0.7, "notes": "ok"}\n'
    )


def test_min_confidence_boundary_is_inclusive(tmp_path):
    src = write_csv(tmp_path / "in.csv", "a1,cat,0.8,\na2,cat,0.79,\na3,cat,1,\n")
    dest = tmp_path / "out.jsonl"
    assert export_to_jsonl(src, dest, min_confidence=0.8) == {"written": 2, "skipped": 1}
    records = read_jsonl(dest)
    assert [r["image_id"] for r in records] == ["a1", "a3"]
    assert records[1]["confidence"] == 1.0 and isinstance(records[1]["confidence"], float)


def test_bad_rows_are_skipped(tmp_path):
    src = write_csv(
        tmp_path / "in.csv",
        "a1,   ,0.9,blank label\na2,dog,,no confidence\na3,dog,high,word\na4,DOG,0.95,fine\n",
    )
    dest = tmp_path / "out.jsonl"
    assert export_to_jsonl(src, dest) == {"written": 1, "skipped": 3}
    assert read_jsonl(dest) == [
        {"image_id": "a4", "label": "dog", "confidence": 0.95, "notes": "fine"}
    ]


def test_header_only_creates_empty_file(tmp_path):
    src = write_csv(tmp_path / "in.csv", "")
    dest = tmp_path / "out.jsonl"
    dest.write_text("stale contents from last run\n")
    assert export_to_jsonl(src, dest) == {"written": 0, "skipped": 0}
    assert dest.read_text() == ""
