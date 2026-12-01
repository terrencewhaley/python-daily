import itertools
from collections.abc import Iterator
from pathlib import Path

import pytest

from solution import batched, iter_records

HERE = Path(__file__).parent
SHARDS = HERE / "shards"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_sample_shards_in_path_order():
    gen = iter_records(SHARDS)
    assert isinstance(gen, Iterator), "iter_records should be a generator, not return a list"
    assert [r["id"] for r in gen] == ["txn-001", "txn-002", "txn-003", "txn-004", "txn-005"]


def test_sample_batches_of_two():
    batches = [[r["id"] for r in b] for b in batched(iter_records(SHARDS), 2)]
    assert batches == [["txn-001", "txn-002"], ["txn-003", "txn-004"], ["txn-005"]]


def test_no_shards_yields_nothing(tmp_path):
    write(tmp_path / "notes.txt", '{"id": "not-a-shard"}\n')
    assert list(iter_records(tmp_path)) == []


def test_bad_line_raises_after_earlier_records_streamed(tmp_path):
    write(tmp_path / "a" / "part-0000.jsonl", '{"id": 1}\n   \n{"id": 2}\n')
    write(tmp_path / "b" / "part-0000.jsonl", '{"id": 3}\n{"id": 4,\n{"id": 5}\n')
    gen = iter_records(tmp_path)
    assert [next(gen)["id"] for _ in range(3)] == [1, 2, 3]
    with pytest.raises(ValueError, match=r"^b/part-0000\.jsonl:2"):
        next(gen)


def test_batched_strings_and_exact_fit():
    assert list(batched("abcdefg", 3)) == [["a", "b", "c"], ["d", "e", "f"], ["g"]]
    assert list(batched([1, 2, 3, 4], 2)) == [[1, 2], [3, 4]]
    assert list(batched([], 5)) == []


def test_batched_is_lazy_and_validates_size():
    counter = itertools.count()
    gen = batched(counter, 3)
    assert next(gen) == [0, 1, 2]
    assert next(gen) == [3, 4, 5]
    assert next(counter) == 6, "batched pulled more items than it needed"
    with pytest.raises(ValueError):
        list(batched([1, 2, 3], 0))
