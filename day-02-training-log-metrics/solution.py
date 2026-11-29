
def parse_epochs(lines: list[str]) -> list[dict]:
    results = []
    for line in lines:
        tokens = line.split() # Create a list of tokens.
        if not any(t.startswith("epoch=") for t in tokens):
            continue # skips lines that don't contain epoch info.

        try:
            row = {}
            for t in tokens:
                if "=" not in t: # Skips info and timestamp lines.
                    continue
                    
                k, v = t.split("=", 1)
                row[k] = int(v) if k == "epoch" else float(v)
        except ValueError:
            continue

        results.append(row)
    return results

def best_epoch(
    lines: list[str], metric: str = "val_loss", higher_is_better: bool = False
) -> int | None:
    rows = parse_epochs(lines)

    rows = [r for r in rows if metric in r]
    if not rows:
        return None

    if higher_is_better:
        best_row = max(rows, key=lambda r: r[metric])
    else:
        best_row = min(rows, key=lambda r: r[metric])
    return best_row["epoch"]