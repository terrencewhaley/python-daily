# Hints (smallest nudge first)

1. `add_argument` can do most of the checking for you: look at its `choices=`, `type=`, `action=` and `default=` parameters. `type=` takes any function that turns a string into a value, not just `int`.

2. For `--label`, write a small function that does `key, sep, value = text.partition("=")` and raises `argparse.ArgumentTypeError` when `sep` is empty; pass it as `type=` together with `action="append"`. That gives you a list of `(key, value)` pairs, and `dict(...)` turns that into the labels (watch out: with no labels the list is `None`, not `[]`). For the prod rule, keep a reference to the parser and call `parser.error("...")`, which prints the message and exits with code 2.
