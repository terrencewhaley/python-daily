import os
from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ServeSettings:
    model_uri: str  # required: no default
    port: int = 8080
    workers: int = 2
    threshold: float = 0.5
    debug: bool = False
    allowed_origins: list[str] = field(default_factory=list)


def load_settings(env: Mapping[str, str] | None = None, prefix: str = "SERVE_") -> ServeSettings:
    ...
