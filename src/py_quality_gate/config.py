"""Utilities for reading project configuration from pyproject.toml."""

import tomllib
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).parents[2]
_PYPROJECT_PATH = _PROJECT_ROOT / "pyproject.toml"


def load_pyproject() -> dict[str, Any]:
    """Load and return the pyproject.toml contents as a dict.

    Returns:
        Parsed TOML content of pyproject.toml.

    Raises:
        FileNotFoundError: If pyproject.toml is not found at the expected path.
    """
    if not _PYPROJECT_PATH.exists():
        raise FileNotFoundError(f"pyproject.toml not found at {_PYPROJECT_PATH}")
    with _PYPROJECT_PATH.open("rb") as fh:
        return tomllib.load(fh)


def get_tool_config(tool: str) -> dict[str, Any]:
    """Return the [tool.<name>] section from pyproject.toml.

    Args:
        tool: Tool name, e.g. ``"ruff"``, ``"vulture"``, ``"pytest"``.

    Returns:
        Configuration mapping for the given tool, or an empty dict if the
        section is absent.
    """
    return load_pyproject().get("tool", {}).get(tool, {})
