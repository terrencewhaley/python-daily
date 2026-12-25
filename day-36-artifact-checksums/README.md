# Day 36 — Artifact Checksums

**Phase:** Scripts and tooling · **Time:** ~25 min

Before the serving fleet loads `fraud-detector:v7`, a deploy script downloads the model bundle from object storage. Last month a half-finished download shipped a truncated `model.onnx` and the pods crash-looped for an hour. The training pipeline already writes a `manifest.json` with a SHA-256 for every file in the bundle, so you'll write the check that compares what's on disk against it, using `hashlib` and `pathlib`.

## Task

Implement two functions in `solution.py`.

**`sha256_file(path, chunk_size=65536)`** → `str`
- Return the lowercase hex SHA-256 of the file's bytes.
- Read the file in binary mode, **`chunk_size` bytes at a time**. Model files can be gigabytes, so never read the whole thing into memory at once.

**`verify_bundle(root, manifest_path)`** → `dict[str, list[str]]`
- `root` is the bundle folder (a `Path`). `manifest_path` is a JSON file shaped like:
  ```json
  {"model": "fraud-detector", "version": "v7",
   "files": {"model.onnx": "<sha256 hex>", "tokenizer/vocab.txt": "<sha256 hex>"}}
  ```
  Keys in `"files"` are paths relative to `root`, written with `/`.
- Return a dict with exactly these four keys, each a **sorted** list of relative paths (as `/` strings):
  - `"ok"`: listed in the manifest, exists, and the hash matches. Compare hashes case-insensitively (some tools write uppercase hex).
  - `"mismatched"`: listed and exists, but the hash differs.
  - `"missing"`: listed but not a file on disk.
  - `"unexpected"`: a file anywhere under `root` (recursively) that the manifest doesn't list. The manifest file itself never counts as unexpected, even when it sits inside `root`.
- Errors:
  - `root` isn't an existing folder → `FileNotFoundError`.
  - The manifest isn't valid JSON, or has no `"files"` key, or `"files"` isn't a dict → `ValueError`.

### Sample

```
bundle/
├── manifest.json
├── model.onnx            contains b"ONNX-weights-v7"
├── tokenizer/vocab.txt   contains b"tampered"
└── notes.txt             contains b"hello\n"
```

`manifest.json`:
```json
{"model": "fraud-detector", "version": "v7", "files": {
  "model.onnx":          "e722eef81d91d1d5bf76c5c0f3ead81d20ba3a269b315e47bb61f916c79e8e3e",
  "tokenizer/vocab.txt": "5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03",
  "config/labels.json":  "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}}
```

```python
verify_bundle(Path("bundle"), Path("bundle/manifest.json"))
# {"ok": ["model.onnx"],
#  "mismatched": ["tokenizer/vocab.txt"],
#  "missing": ["config/labels.json"],
#  "unexpected": ["notes.txt"]}
```

## Check your work

```bash
pytest -q
```

The tests build bundles in pytest's `tmp_path` fixture, a fresh temporary folder per test. Worth a peek at how it works.

## JS → Python

`hashlib.sha256()` is Node's `crypto.createHash("sha256")`: you `.update(chunk)` it repeatedly and call `.hexdigest()` at the end (Node's `.digest("hex")`). Reading in chunks is Python's version of piping a `fs.createReadStream` into the hash.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
