"""Tests that validate pyproject.toml and Makefile are correctly configured.

These tests act as a regression guard: if a threshold is accidentally relaxed
(e.g. max-complexity raised to 100) or a required target is removed from the
Makefile, the test suite will fail immediately.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from py_quality_gate.config import get_tool_config, load_pyproject

_ROOT = Path(__file__).parents[1]
_MAKEFILE = _ROOT / "Makefile"

_REQUIRED_RUFF_RULES = ["C90", "D", "E", "F", "I", "RUF", "S", "UP", "W"]

_REQUIRED_MAKEFILE_TARGETS = [
    "all",
    "complexity",
    "deadcode",
    "duplicate",
    "format",
    "halstead",
    "lint",
    "maintainability",
    "mutation",
    "security",
    "test",
    "typecheck",
]


class TestLoadPyproject:
    """Unit tests for the load_pyproject utility function."""

    def test_returns_dict(self) -> None:
        """load_pyproject returns a non-empty dictionary."""
        result = load_pyproject()
        assert isinstance(result, dict)
        assert result

    def test_project_name(self) -> None:
        """Project name matches the expected value."""
        assert load_pyproject()["project"]["name"] == "py-quality-gate"

    def test_raises_for_missing_file(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """FileNotFoundError is raised when pyproject.toml does not exist."""
        import py_quality_gate.config as cfg_mod

        monkeypatch.setattr(cfg_mod, "_PYPROJECT_PATH", tmp_path / "nonexistent.toml")
        with pytest.raises(FileNotFoundError):
            load_pyproject()


class TestGetToolConfig:
    """Unit tests for the get_tool_config utility function."""

    def test_returns_dict_for_known_tool(self) -> None:
        """get_tool_config returns a non-empty dict for a configured tool."""
        result = get_tool_config("ruff")
        assert isinstance(result, dict)
        assert result

    def test_returns_empty_for_unknown_tool(self) -> None:
        """get_tool_config returns an empty dict for an unconfigured tool."""
        assert get_tool_config("__nonexistent_tool__") == {}


class TestRuffConfiguration:
    """Validate that ruff is configured with the required rules and thresholds."""

    def test_lint_section_present(self) -> None:
        """[tool.ruff.lint] section must exist and be non-empty."""
        lint = get_tool_config("ruff").get("lint", {})
        assert lint, "[tool.ruff.lint] section is missing or empty"

    @pytest.mark.parametrize("rule", _REQUIRED_RUFF_RULES)
    def test_required_rule_selected(self, rule: str) -> None:
        """Each required ruff rule prefix must be present in lint.select."""
        select: list[str] = get_tool_config("ruff")["lint"]["select"]
        assert rule in select, f"ruff rule '{rule}' is not in lint.select"

    def test_mccabe_max_complexity_is_10(self) -> None:
        """McCabe max-complexity must be set to exactly 10."""
        mccabe = get_tool_config("ruff")["lint"]["mccabe"]
        assert mccabe["max-complexity"] == 10

    def test_pydocstyle_convention_is_google(self) -> None:
        """Pydocstyle convention must be set to 'google'."""
        pydocstyle = get_tool_config("ruff")["lint"]["pydocstyle"]
        assert pydocstyle["convention"] == "google"

    def test_s101_ignored_in_tests(self) -> None:
        """S101 (use of assert) must be suppressed for test files."""
        per_file: dict[str, list[str]] = get_tool_config("ruff")["lint"][
            "per-file-ignores"
        ]
        assert "S101" in per_file["tests/**"]


class TestVultureConfiguration:
    """Validate that vulture paths and exclusions are properly configured."""

    def test_src_in_paths(self) -> None:
        """'src' must be listed in vulture paths."""
        assert "src" in get_tool_config("vulture")["paths"]

    def test_tests_in_paths(self) -> None:
        """'tests' must be listed in vulture paths."""
        assert "tests" in get_tool_config("vulture")["paths"]

    def test_fixtures_excluded(self) -> None:
        """tests/fixtures must be excluded from vulture scanning."""
        assert "tests/fixtures" in get_tool_config("vulture")["exclude"]


class TestPytestConfiguration:
    """Validate that pytest is configured to enforce coverage requirements."""

    def _addopts(self) -> str:
        return str(get_tool_config("pytest")["ini_options"]["addopts"])

    def test_coverage_source_is_src(self) -> None:
        """Coverage must be collected from the src/ directory."""
        assert "--cov=src" in self._addopts()

    def test_coverage_fail_under_80(self) -> None:
        """Build must fail if coverage falls below 80%."""
        assert "--cov-fail-under=80" in self._addopts()


class TestMakefileTargets:
    """Validate that all required Makefile targets are defined."""

    @pytest.mark.parametrize("target", _REQUIRED_MAKEFILE_TARGETS)
    def test_target_is_defined(self, target: str) -> None:
        """Each required target must have a recipe in the Makefile."""
        content = _MAKEFILE.read_text()
        assert f"{target}:" in content, f"Makefile target '{target}:' is not defined"

    def test_all_chains_core_targets(self) -> None:
        """The 'all' target must chain every core quality gate target."""
        content = _MAKEFILE.read_text()
        all_line = next(
            (line for line in content.splitlines() if line.startswith("all:")),
            None,
        )
        assert all_line is not None, "'all:' target not found in Makefile"
        for target in ("lint", "format", "typecheck", "test", "security", "duplicate"):
            assert target in all_line, f"'all' is missing dependency: '{target}'"
