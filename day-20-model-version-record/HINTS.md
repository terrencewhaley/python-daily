# Hints (smallest nudge first)

1. Put `@dataclass` on the class and declare the fields as annotated class attributes (`name: str`, `stage: str = "staging"`). A mutable default like `{}` isn't allowed directly; look at what `field(...)` (already imported) can do for you. `__post_init__` runs right after the generated `__init__`, so `self.stage` and `self.version` are already set there.

2. For `metrics`, use `field(default_factory=dict)`. In `from_dict`, normalize the version with `int(str(data["version"]).removeprefix("v"))`, then pass only the keys you know about, e.g. `cls(data["name"], version, **{k: data[k] for k in ("stage", "metrics") if k in data})`. For `latest_by_name`, loop once and keep a `best` dict: replace `best[mv.name]` when the name is new or `mv.version` is higher.
