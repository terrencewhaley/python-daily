# Day 31 — Deploy CLI

**Phase:** Scripts and tooling · **Time:** ~25 min

Welcome to the scripts-and-tooling phase. Your team deploys models by running a little command-line script from CI, and right now it's a pile of `sys.argv[1]` lookups that crash with an `IndexError` when someone forgets an argument. Rebuild it with `argparse`, so bad input gets a clear error message and exit code 2, and good input becomes a JSON deploy plan that the next CI step can read.

## Task

Implement two functions in `solution.py`.

**`build_parser()`** → `argparse.ArgumentParser` with:

| Argument | Rules |
|---|---|
| `model` | positional, string (e.g. `fraud-detector`) |
| `version` | positional, string (e.g. `v7`) |
| `--env` | one of `dev`, `staging`, `prod`; default `dev` |
| `--replicas` | integer; default `1` |
| `--label` | `KEY=VALUE`, can be given many times; default none. A label without `=` is an error. Split on the **first** `=` only. |
| `--dry-run` | flag; `False` unless given |

**`main(argv=None)`** → `int`

- Parse `argv` (a list of strings; `None` means use the real command line, which `parse_args` already does for you).
- Extra rule: `--env prod` needs `--replicas` of **at least 2**. Otherwise, fail the same way argparse fails (message on stderr, exit code 2) and mention `replicas` in the message.
- On success, print **one** JSON object to stdout with the keys `model`, `version`, `env`, `replicas`, `labels` (a dict), `dry_run`, then return `0`.
- Any bad input (unknown env, `--replicas three`, `--label team`, missing positional) → `SystemExit` with code `2`. Let argparse do this for you; don't catch it.

### Sample

```bash
python solution.py fraud-detector v7 --env staging --replicas 3 --label team=risk --label tier=gold --dry-run
```

```json
{"model": "fraud-detector", "version": "v7", "env": "staging", "replicas": 3, "labels": {"team": "risk", "tier": "gold"}, "dry_run": true}
```

```bash
python solution.py fraud-detector v7 --env prod
# usage: solution.py [-h] ...
# solution.py: error: prod needs --replicas of at least 2
# (exit code 2)
```

## Check your work

```bash
pytest -q
```

## JS → Python

`argparse` is the stdlib version of `yargs` or `commander`: you declare arguments, and it handles parsing, `--help`, type conversion and errors. One difference: on bad input it doesn't throw an error you have to catch. It prints usage and calls `sys.exit(2)`, which shows up as `SystemExit` in Python.

Stuck? Ask Claude Code for a hint (see `HINTS.md`, but try not to peek).
