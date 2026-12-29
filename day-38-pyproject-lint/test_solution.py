from pathlib import Path

import pytest

from solution import lint_pyproject, wheel_filename

DATA = Path(__file__).parent / "data"

CLEAN = """
[project]
name = "feature_store.sdk"
version = "0.9.12"
requires-python = ">=3.11"
dependencies = ["pandas>=2.2,<3", "pyarrow==16.1.0", "uvicorn[standard]~=0.30"]

[project.scripts]
fs-sync = "feature_store.sdk.cli:sync_main"
"""


def write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "pyproject.toml"
    p.write_text(text)
    return p


def test_sample_file():
    assert lint_pyproject(DATA / "pyproject.toml") == [
        "project.version '1.5' is not X.Y.Z",
        "project.requires-python is missing",
        "dependency 'numpy' has no version constraint",
        "dependency 'tomli; python_version < '3.11'' has no version constraint",
        "script 'fraud-health' has bad entry point 'fraud_client.health'",
    ]


def test_clean_file_has_no_problems(tmp_path):
    assert lint_pyproject(write(tmp_path, CLEAN)) == []


def test_dynamic_version_and_optional_sections(tmp_path):
    # version comes from git tags; no dependencies or scripts at all is fine
    text = """
[project]
name = "drift-stats"
dynamic = ["version"]
requires-python = ">=3.12"
"""
    assert lint_pyproject(write(tmp_path, text)) == []


def test_missing_and_bad_name_and_version(tmp_path):
    no_name = '[project]\nversion = "1.0.0"\nrequires-python = ">=3.11"\n'
    assert lint_pyproject(write(tmp_path, no_name)) == ["project.name is missing"]

    bad = '[project]\nname = "-fraud client"\nrequires-python = ">=3.11"\n'
    assert lint_pyproject(write(tmp_path, bad)) == [
        "project.name '-fraud client' is not a valid package name",
        "project.version is missing",
    ]


def test_no_project_table_and_invalid_toml(tmp_path):
    only_build = '[build-system]\nrequires = ["hatchling"]\n'
    assert lint_pyproject(write(tmp_path, only_build)) == ["missing [project] table"]

    with pytest.raises(ValueError):
        lint_pyproject(write(tmp_path, '[project\nname = "oops"\n'))


@pytest.mark.parametrize(
    "name, version, expected",
    [
        ("fraud-client", "1.4.3", "fraud_client-1.4.3-py3-none-any.whl"),
        ("Fraud.Client", "2.0.0", "fraud_client-2.0.0-py3-none-any.whl"),
        ("feature--store__SDK", "0.9.12", "feature_store_sdk-0.9.12-py3-none-any.whl"),
        ("numpy", "1.26.4", "numpy-1.26.4-py3-none-any.whl"),
    ],
)
def test_wheel_filename(name, version, expected):
    assert wheel_filename(name, version) == expected
