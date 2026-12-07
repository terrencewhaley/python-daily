# Day 22 — Artifact Disk Report
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your team's experiment runs all write to one shared `artifacts/` volume (one folder per run: checkpoints, logs, plots, exported models), and it's at 92% again. Before anyone starts deleting things, you want a quick report: how much space is used in total, which file types eat it, and which runs are the biggest offenders. Time to meet `pathlib`.

## Task
Implement `disk_report(root, *, top_n=3)` in `solution.py`. `root` is a `pathlib.Path`. It returns a `dict`:

```python
{"total_bytes": int, "by_suffix": {suffix: bytes}, "largest_runs": [(run_name, bytes), ...]}
```

- Walk `root` **recursively** and count every **file** (not directories) by its size in bytes.
- **Hidden things are ignored:** skip any file whose path *relative to `root`* has a part starting with `.`. That covers hidden files (`.DS_Store`) and everything inside hidden folders (`run-a/.ipynb_checkpoints/…`).
- `total_bytes`: sum of all counted files, including loose files sitting directly in `root`.
- `by_suffix`: bytes per file extension, lowercased (`.PT` and `.pt` are the same bucket). Use the **last** extension only (`model.tar.gz` → `.gz`). Files with no extension go under `"(none)"`.
- `largest_runs`: every non-hidden **top-level folder** of `root` is a run (even an empty one, at 0 bytes). A run's size is the total of all counted files anywhere inside it. Sort biggest first; ties by run name A→Z. Return only the first `top_n`. Loose files in `root` don't belong to any run.
- Errors: `root` doesn't exist → `FileNotFoundError`. `root` exists but isn't a folder → `NotADirectoryError`. `top_n` negative → `ValueError` (`0` is fine and gives `[]`).
- An empty `root` → `{"total_bytes": 0, "by_suffix": {}, "largest_runs": []}`.

### Sample
```
artifacts/
├── NOTES                         40 bytes
├── .DS_Store                      8 bytes   (hidden: ignored)
├── run-a/
│   ├── model.pt                1000 bytes
│   ├── train.log                200 bytes
│   └── .ipynb_checkpoints/
│       └── eval.ipynb           500 bytes   (inside hidden folder: ignored)
├── run-b/
│   ├── ckpt/epoch-1.PT         1000 bytes
│   ├── ckpt/epoch-2.pt         1000 bytes
│   └── export/model.tar.gz      300 bytes
└── run-c/                                   (empty)
```

```python
disk_report(Path("artifacts"), top_n=2)
# {
#     "total_bytes": 3540,
#     "by_suffix": {".pt": 3000, ".log": 200, ".gz": 300, "(none)": 40},
#     "largest_runs": [("run-b", 2300), ("run-a", 1200)],
# }
```

## Check your work
```bash
pytest -q
```

The tests build little folder trees on the fly with pytest's built-in `tmp_path` fixture (a fresh temp `Path` per test), so there are no data files to look at. Peek at `make_tree` in `test_solution.py` to see how.

## JS → Python
`pathlib.Path` is like Node's `path` + `fs` rolled into one object: `root / "run-a" / "model.pt"` replaces `path.join(...)`, and `p.rglob("*")`, `p.is_file()`, `p.stat().st_size`, `p.suffix` and `p.relative_to(root).parts` replace a hand-written recursive `fs.readdirSync` walk.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
