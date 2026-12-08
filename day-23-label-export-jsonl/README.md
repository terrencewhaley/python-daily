# Day 23 — Label Export to JSONL
**Phase:** Pythonic idioms + stdlib · **Time:** ~25 min

Your annotation vendor delivers labels as a CSV export, but the training pipeline reads JSON Lines (one JSON object per line). The export is messy: labels with stray spaces and mixed case, missing labels, confidences like `n/a`, and a free-text `notes` column full of commas and quotes. Write the converter, using the `csv` and `json` modules instead of hand-parsing.

## Task
Implement `export_to_jsonl(src, dest, *, min_confidence=0.5)` in `solution.py`. `src` and `dest` are `pathlib.Path`s.

- `src` is a CSV with the header `image_id,label,confidence,notes`. Fields may be quoted and contain commas or `""` (escaped quotes), so parse it with the `csv` module.
- For each row, in file order:
  - `label` is stripped of surrounding whitespace and lowercased (`" Dog "` → `"dog"`).
  - **Skip** the row if the cleaned label is empty, if `confidence` can't be parsed as a float (`"n/a"`, `""`), or if `confidence < min_confidence`. A confidence **equal** to `min_confidence` is kept.
  - Otherwise write one line to `dest`: a JSON object with keys in this order: `image_id` (str), `label` (str), `confidence` (float), `notes` (str, unchanged), produced by `json.dumps(record)` and followed by `"\n"`.
- Always create/overwrite `dest`, even when nothing is written (it's then an empty file).
- Return `{"written": <rows written>, "skipped": <rows skipped>}`.

### Sample
`labels_export.csv` (in this folder):
```
image_id,label,confidence,notes
img_0001,Cat,0.92,clear shot
img_0002, dog ,0.81,"two dogs, one partially hidden"
img_0003,,0.99,missing label
img_0004,cat,0.31,blurry
img_0005,bird,n/a,annotator unsure
img_0006,Bird,0.5,"says ""maybe hawk"", backlit"
```

```python
export_to_jsonl(Path("labels_export.csv"), Path("labels.jsonl"))
# {"written": 3, "skipped": 3}
```

`labels.jsonl`:
```
{"image_id": "img_0001", "label": "cat", "confidence": 0.92, "notes": "clear shot"}
{"image_id": "img_0002", "label": "dog", "confidence": 0.81, "notes": "two dogs, one partially hidden"}
{"image_id": "img_0006", "label": "bird", "confidence": 0.5, "notes": "says \"maybe hawk\", backlit"}
```

## Check your work
```bash
pytest -q
```

## JS → Python
`csv.DictReader` is like piping a file through `csv-parse` with `{ columns: true }`: each row arrives as an object keyed by the header. `json.dumps(obj)` is `JSON.stringify(obj)`, and Python dicts keep insertion order just like JS object string keys, so the output key order is the order you built the dict in.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
