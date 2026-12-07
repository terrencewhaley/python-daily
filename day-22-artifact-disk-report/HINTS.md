# Hints (smallest nudge first)

1. `root.rglob("*")` yields every path under `root`, files and folders alike, as `Path` objects. For each one, `rel = path.relative_to(root)` gives you `rel.parts`, a tuple like `("run-a", ".ipynb_checkpoints", "eval.ipynb")`. That tuple answers two questions at once: is anything hidden (`any(part.startswith(".") for part in rel.parts)`), and which run does this file belong to (`rel.parts[0]`, but only when `len(rel.parts) > 1`).

2. Check the errors up front with `root.exists()` and `root.is_dir()`. Seed the runs first so empty ones still show up: `runs = {p.name: 0 for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")}`. Then in one loop over `rglob`, skip non-files and hidden paths, grab `size = path.stat().st_size`, and add it to the total, to a `defaultdict(int)` keyed by `path.suffix.lower() or "(none)"`, and to `runs[rel.parts[0]]` when it's a run file. Finish with `sorted(runs.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]`.
