"""Behavioral tests that validate each quality gate tool detects issues correctly.

Each test class runs the actual CLI tool as a subprocess against either the
project's own source code (acceptance) or a known-bad temporary file
(detection). This prevents false negatives: situations where a tool is
installed but silently fails to catch real problems.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

_SRC = Path(__file__).parents[1] / "src"
_TESTS = Path(__file__).parents[1] / "tests"

# Duplicate function body large enough to exceed lizard's token threshold.
# The two functions using this body will register ~98% duplicate rate.
_DUPLICATE_BODY = (
    "    results = []\n"
    "    processed = 0\n"
    "    skipped = 0\n"
    "    for item in data:\n"
    "        if item > threshold_high:\n"
    "            results.append(item * multiplier)\n"
    "            processed += 1\n"
    "        elif item < threshold_low:\n"
    "            results.append(item * (-multiplier))\n"
    "            processed += 1\n"
    "        elif item == 0:\n"
    "            skipped += 1\n"
    "        else:\n"
    "            results.append(item)\n"
    "            processed += 1\n"
    "    return results, processed, skipped\n"
)


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run a CLI command and return the completed process.

    Args:
        cmd: Command and arguments as a list of strings.
        cwd: Optional working directory for the subprocess.

    Returns:
        The completed process with stdout and stderr captured as text.
    """
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


class TestRuffBehavior:
    """ruff must lint and format the project correctly and flag violations."""

    def test_project_source_passes_lint(self) -> None:
        """src/ must pass ruff lint with zero errors."""
        result = _run(["ruff", "check", str(_SRC)])
        assert result.returncode == 0, f"ruff found issues in src/:\n{result.stdout}"

    def test_project_passes_format_check(self) -> None:
        """src/ and tests/ must already comply with ruff formatting rules."""
        result = _run(["ruff", "format", "--check", str(_SRC), str(_TESTS)])
        assert result.returncode == 0, "Code is not formatted — run 'make format'"

    def test_detects_undefined_name(self, tmp_path: Path) -> None:
        """F821: references to undefined names must be flagged."""
        f = tmp_path / "bad.py"
        f.write_text("x = undefined_name\n")
        result = _run(["ruff", "check", str(f)])
        assert result.returncode != 0
        assert "F821" in result.stdout

    def test_detects_bare_except(self, tmp_path: Path) -> None:
        """E722: bare except clauses must be flagged."""
        f = tmp_path / "bad.py"
        f.write_text("try:\n    pass\nexcept:\n    pass\n")
        result = _run(["ruff", "check", str(f)])
        assert result.returncode != 0
        assert "E722" in result.stdout

    def test_detects_assert_in_source(self, tmp_path: Path) -> None:
        """S101: assert statements in non-test source code must be flagged."""
        f = tmp_path / "source.py"
        f.write_text("assert True\n")
        result = _run(["ruff", "check", str(f)])
        assert result.returncode != 0
        assert "S101" in result.stdout


class TestTyBehavior:
    """ty must enforce static type correctness and flag type errors."""

    def test_project_source_passes(self) -> None:
        """src/ must pass ty check with no diagnostics."""
        result = _run(["ty", "check", str(_SRC)])
        assert result.returncode == 0, f"ty found errors in src/:\n{result.stdout}"

    def test_detects_type_mismatch(self, tmp_path: Path) -> None:
        """Ty must flag an unsupported operator between str and int."""
        f = tmp_path / "bad.py"
        f.write_text("def greet(name: str) -> str:\n    return name + 1\n")
        result = _run(["ty", "check", str(f)])
        assert result.returncode != 0, "ty should detect str + int type mismatch"


class TestVultureBehavior:
    """vulture must detect unused functions and variables."""

    def test_project_source_passes(self) -> None:
        """src/ and tests/ must contain no dead code."""
        result = _run(["vulture", str(_SRC), str(_TESTS)])
        assert result.returncode == 0, f"vulture found dead code:\n{result.stdout}"

    def test_detects_unused_function(self, tmp_path: Path) -> None:
        """Unused top-level functions must be reported."""
        f = tmp_path / "dead.py"
        f.write_text("def never_called() -> None:\n    pass\n")
        result = _run(["vulture", str(f)])
        assert result.returncode != 0, "vulture should flag an unused function"
        assert "never_called" in result.stdout

    def test_detects_unused_variable(self, tmp_path: Path) -> None:
        """Unused local variables must be reported."""
        f = tmp_path / "dead.py"
        f.write_text("def func() -> None:\n    unused = 42\n")
        result = _run(["vulture", str(f)])
        assert result.returncode != 0
        assert "unused" in result.stdout


class TestRadonBehavior:
    """radon must correctly measure cyclomatic complexity and maintainability."""

    def test_project_has_no_high_complexity(self) -> None:
        """No function in src/ must have cyclomatic complexity at grade C or worse."""
        result = _run(["radon", "cc", "-s", "-n", "C", str(_SRC)])
        assert result.returncode == 0
        assert result.stdout.strip() == "", (
            f"High-complexity functions found in src/:\n{result.stdout}"
        )

    def test_project_maintainability_passes(self) -> None:
        """No module in src/ must have MI below grade B (< 65)."""
        result = _run(["radon", "mi", "-s", "-n", "B", "-m", "65", str(_SRC)])
        assert result.returncode == 0
        assert result.stdout.strip() == "", (
            f"Modules below maintainability grade B:\n{result.stdout}"
        )

    def test_cc_detects_high_complexity(self, tmp_path: Path) -> None:
        """Radon cc must flag functions with CCN above 10 (grade C or worse)."""
        branches = "\n".join(
            f"    elif x == {i}:\n        return {i}" for i in range(1, 15)
        )
        code = (
            "def complex_func(x):\n"
            "    if x == 0:\n"
            "        return 0\n"
            f"{branches}\n"
            "    else:\n"
            "        return -1\n"
        )
        f = tmp_path / "complex.py"
        f.write_text(code)
        result = _run(["radon", "cc", "-s", "-n", "C", str(f)])
        assert "complex_func" in result.stdout, (
            "radon cc should flag the high-complexity function"
        )

    def test_mi_detects_low_maintainability(self, tmp_path: Path) -> None:
        """Radon mi must flag modules whose MI falls below grade B."""
        # 60 iterations x 6 lines each (~360 lines) with many unique operators
        # and operands drives Halstead volume and CCN high enough that radon
        # assigns grade C (MI ~0), which is below grade B threshold.
        _ops = ["+", "-", "*", "//", "%", "**", "&", "|", "^", "<<"]
        args = "a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t"
        lines = [f"def mega({args}):", "    result = 0"]
        for idx in range(60):
            var = chr(ord("a") + (idx % 20))
            op = _ops[idx % len(_ops)]
            lines += [
                f"    if result {op} {idx} == {idx * 2}:",
                f"        result = result {op} {var} + {idx}",
                f"    elif result > {idx}:",
                f"        result -= {var} - {idx}",
                "    else:",
                f"        result *= {idx} + 1",
            ]
        lines.append("    return result")
        f = tmp_path / "low_mi.py"
        f.write_text("\n".join(lines))
        result = _run(["radon", "mi", "-s", "-n", "B", str(f)])
        assert f.name in result.stdout, (
            "radon mi should report the low-maintainability module"
        )


class TestLizardBehavior:
    """lizard must detect duplicate code blocks reliably."""

    def test_project_has_no_duplicates(self) -> None:
        """src/ must report 0% duplicate code."""
        result = _run(["lizard", "-Eduplicate", str(_SRC)])
        assert result.returncode == 0
        assert "Total duplicate rate: 0.00%" in result.stdout, (
            f"Unexpected duplicates in src/:\n{result.stdout}"
        )

    def test_detects_duplicate_blocks(self, tmp_path: Path) -> None:
        """Lizard must report non-zero duplicate rate for identical function bodies."""
        sig = "def {name}(data, threshold_high, threshold_low, multiplier):\n"
        code = (
            sig.format(name="process_alpha")
            + _DUPLICATE_BODY
            + "\n\n"
            + sig.format(name="process_beta")
            + _DUPLICATE_BODY
        )
        f = tmp_path / "dup.py"
        f.write_text(code)
        result = _run(["lizard", "-Eduplicate", str(f)])
        assert "Total duplicate rate: 0.00%" not in result.stdout, (
            "lizard should detect the identical function bodies as duplicates"
        )


class TestPipAuditBehavior:
    """pip-audit must scan dependencies and report any known CVEs."""

    def test_runs_without_crash(self) -> None:
        """pip-audit must exit with 0 (clean) or 1 (vulnerabilities found)."""
        result = _run(["pip-audit"])
        assert result.returncode in (0, 1), (
            f"pip-audit exited unexpectedly ({result.returncode}):\n{result.stderr}"
        )
        assert (result.stdout + result.stderr).strip(), "pip-audit produced no output"

    def test_no_known_vulnerabilities(self) -> None:
        """Dev dependencies must have no known CVEs."""
        result = _run(["pip-audit"])
        assert result.returncode == 0, (
            "Vulnerable dependencies detected — run 'pip-audit' for details"
        )
