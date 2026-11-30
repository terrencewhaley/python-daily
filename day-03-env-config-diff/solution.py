from collections.abc import Collection


def diff_env(
    old: dict[str, str], new: dict[str, str], ignore: Collection[str] = ()
) -> dict:
    skip = set(ignore)
    old_keys = old.keys() - skip
    new_keys = new.keys() - skip

    added = sorted(new_keys - old_keys)
    removed = sorted(old_keys - new_keys)
    shared = sorted(old_keys & new_keys) 

    changed = {}

    for key in shared:
        if old[key] != new[key]:
            changed[key] = (old[key], new[key])
    return {
        "added": added,
        "removed": removed,
        "changed": changed
    }


def format_diff(
    old: dict[str, str], new: dict[str, str], ignore: Collection[str] = ()
) -> list[str]:
    restricted_tuple = ("_SECRET", "_PASSWORD", "_TOKEN")

    def show(key, value):
        if key.endswith(restricted_tuple):
            return "***"
        return value
    
    diff = diff_env(old, new, ignore)
    result = []

    for key in diff["added"]:
        result.append(f"+ {key}={show(key, new[key])}")
    for key in diff["removed"]:
        result.append(f"- {key}")
    for key, (old_value, new_value) in sorted(diff["changed"].items()):
        result.append(f"~ {key}: {show(key, old_value)} -> {show(key, new_value)}")

    return result or ["no changes"]
