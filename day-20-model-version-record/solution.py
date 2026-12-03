from dataclasses import dataclass, field

STAGES = ("staging", "production", "archived")


# TODO: turn this into a dataclass with fields:
#   name: str, version: int, stage: str = "staging", metrics: dict[str, float] = (a fresh {} each time)
class ModelVersion:
    def __post_init__(self) -> None:
        ...

    @property
    def ref(self) -> str:
        ...

    @classmethod
    def from_dict(cls, data: dict) -> "ModelVersion":
        ...


def latest_by_name(versions: list[ModelVersion]) -> dict[str, ModelVersion]:
    ...
