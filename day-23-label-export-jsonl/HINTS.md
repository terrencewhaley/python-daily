# Hints (smallest nudge first)

1. Don't `line.split(",")`: look at the `notes` column for `img_0002` and `img_0006`. Open the file with `open(src, newline="")` and hand it to `csv.DictReader`, which gives you one `dict` per row keyed by the header names, with quoted commas and `""` escapes already handled. Open `dest` for writing at the same time in one `with` statement: `with open(src, newline="") as f_in, open(dest, "w") as f_out:`.

2. For each row: `label = row["label"].strip().lower()`. Turn the confidence into a float inside `try: ... except ValueError:` and treat a failure as a skip (`continue` after bumping a counter). Skip too when `not label` or `confidence < min_confidence`. Otherwise build the record dict in the right key order and write `json.dumps(record) + "\n"`. Return `{"written": written, "skipped": skipped}`.
