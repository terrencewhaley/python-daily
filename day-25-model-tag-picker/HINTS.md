# Hints (smallest nudge first)

1. Turn each version into something Python can compare numerically instead of as text: `(1, 10, 0) > (1, 9, 3)` is `True` because tuples compare element by element, just like `int("10") > int("9")`. Write the regex once at module level with named groups, e.g. `(?P<major>\d+)`, and use `re.fullmatch` so nothing extra can sneak in before or after.

2. Pattern idea: `r"(?P<model>[a-z0-9]+(?:-[a-z0-9]+)*)-v(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)(?:-rc(?P<rc>\d+))?"`. An unmatched optional group is `None`. For ordering RCs below finals, build a sort key like `(version, rc is None, rc or 0)`: `False < True`, so the final release wins on the same version. In `latest_versions`, keep a `best: dict[str, tuple[key, tag]]`, `try`/`except ValueError: continue` around `parse_tag`, skip RCs when `not include_rc`, and replace the entry when the new key is bigger.
