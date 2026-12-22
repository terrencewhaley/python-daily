import subprocess


def run_preflight(
    checks: dict[str, list[str]],
    timeout: float = 5.0,
) -> dict[str, dict]:
    ...
