from collections.abc import Collection


def parse_image(ref: str) -> tuple[str, str, str]:
    stripped_ref = ref.strip()

    if not stripped_ref:
        raise ValueError("Ref cannot be empty")

    parts = stripped_ref.split("/")
    first_seg = parts[0]
    has_registry = len(parts) > 1 and ('.' in first_seg or ':' in first_seg or first_seg == 'localhost')

    if has_registry:
        registry = first_seg
        rest = parts[1:]
    else: 
        registry = "docker.io"
        rest = parts

    last_seg = rest[-1]

    if ":" in last_seg:
        name, tag = last_seg.rsplit(":", 1)
        if not tag:
            raise ValueError("Tag is an empty string")
    else:
        name = last_seg
        tag = "latest"

    repo = "/".join(rest[:-1] + [name])

    return registry, repo, tag
    

    


def audit_images(
    refs: list[str], allowed_registries: Collection[str] = ("ghcr.io",)
) -> list[str]:

    results = []

    # Cycle through refs starting from position 1.
    for n, ref in enumerate(refs, start=1):
        ref = ref.strip()
    # skip blank/whitespace only entries.
        if not ref:
            continue

        # try to parse; if it's invalid, add the "invalid reference" line and move on
        try:
            registry, repo, tag = parse_image(ref)
        except ValueError:
            results.append(f"#{n} {ref}: invalid reference")
            continue
        # registry not allowed? add a line
        if registry not in allowed_registries:
            results.append(f"#{n} {ref}: registry '{registry}' not allowed")
        # tag is latest? add a line
        if tag == "latest":
            results.append(f"#{n} {ref}: unpinned tag 'latest'")

    else:
        return results

