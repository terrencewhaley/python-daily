# Hints (smallest nudge first)

1. For the hash: open with `"rb"`, make one `hashlib.sha256()` object, and keep calling `.update()` on it while `f.read(chunk_size)` still returns bytes (an empty `b""` means end of file). For the bundle: think in **sets**. What's on disk is one set of relative paths, what the manifest lists is another.

2. `root.rglob("*")` walks everything; keep only `p.is_file()` and turn each into `p.relative_to(root).as_posix()`. Skip the manifest by comparing `p.resolve() == manifest_path.resolve()`. Then `listed - on_disk` is missing, `on_disk - listed` is unexpected, and only the paths in both need hashing. Wrap `json.loads(...)` in `try/except json.JSONDecodeError` and re-raise as `ValueError`.
