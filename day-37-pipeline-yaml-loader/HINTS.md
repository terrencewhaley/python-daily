# Hints (smallest nudge first)

1. Split the work: `expand_env` is a small recursive function with three cases (str, dict, list, plus "anything else, return as is"). `load_pipeline` is read → parse → check shape → expand → fill defaults. Catch `yaml.YAMLError` and re-raise it as `ValueError`.

2. One regex finds every placeholder: `r"\$\{([A-Z_][A-Z0-9_]*)(?::-([^}]*))?\}"`. Pass `re.sub` a function: inside it, `m.group(1)` is the name and `m.group(2)` is the default (`None` when there was no `:-`). For defaults, `{"gpu": False, "retries": 0, **stage}` keeps whatever the stage already set, and a `set` of seen names catches duplicates.
