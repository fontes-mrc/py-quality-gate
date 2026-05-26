# py-quality-gate

Reference project with standard **quality gate** configuration for Python projects. Ready to be reused as a template.

## Tools

| Tool | What it checks | Make target |
|---|---|---|
| **ruff** | Lint (style, imports, security via `S` rules) + formatting | `make lint` / `make format` |
| **ty** | Static type checking | `make typecheck` |
| **vulture** | Dead code (unused functions / variables) | `make deadcode` |
| **lizard** | Duplicate code detection | `make duplicate` |
| **radon** | Cyclomatic complexity, Maintainability Index (MI), Halstead metrics | `make maintainability` / `make halstead` |
| **pip-audit** | Dependency vulnerability scanning | `make security` |
| **pytest + pytest-cov** | Unit tests with coverage (minimum 80%) | `make test` |
| **mutmut** | Mutation testing (nightly CI / manual trigger) | `make mutation` |

---

## Local setup

**Prerequisite:** [`uv`](https://docs.astral.sh/uv/)

```bash
git clone <repo-url>
cd py-quality-gate

# Create venv and install all dev dependencies
uv sync --group dev

source .venv/bin/activate
```

### Install pre-commit hooks

```bash
# Commit-time hooks
pre-commit install

# Push-time hooks (for the fast pytest run)
pre-commit install --hook-type pre-push
```

---

## Makefile commands

```bash
make lint            # ruff check  — full lint
make format          # ruff format — format source code
make typecheck       # ty check    — static type checking
make deadcode        # vulture     — detect dead code
make duplicate       # lizard      — detect duplicate code blocks
make complexity      # radon cc+mi — cyclomatic complexity + maintainability index
make maintainability # radon mi    — maintainability index only
make halstead        # radon hal   — Halstead metrics
make security        # pip-audit   — dependency vulnerability audit
make test            # pytest      — tests with coverage ≥ 80%
make mutation        # mutmut      — mutation tests (slow)
make all             # run all targets above (except mutation)
```

---

## Pre-commit hooks

Create `.pre-commit-config.yaml` at the project root:

```yaml
repos:
  # Ruff: linter + formatter
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.11.12
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  # Local hooks (require the virtual environment to be active)
  - repo: local
    hooks:
      # ty: static type checking
      - id: ty
        name: ty (typecheck)
        entry: ty check
        language: system
        types: [python]
        pass_filenames: false

      # vulture: dead code detection
      - id: vulture
        name: vulture (dead code)
        entry: vulture src tests
        language: system
        types: [python]
        pass_filenames: false

      # lizard: duplicate code detection
      - id: lizard-duplicate
        name: lizard (duplicate code)
        entry: lizard -Eduplicate src/
        language: system
        types: [python]
        pass_filenames: false

      # radon: maintainability index (MI ≥ B / 65)
      - id: radon-mi
        name: radon (maintainability index)
        entry: radon mi -s -n B -m 65 src/
        language: system
        types: [python]
        pass_filenames: false

      # pip-audit: dependency vulnerability scanning
      - id: pip-audit
        name: pip-audit (security)
        entry: pip-audit
        language: system
        pass_filenames: false

      # Fast pytest — runs on push only, not on every commit
      - id: pytest-fast
        name: pytest (fast, pre-push)
        entry: pytest -x -q --no-cov
        language: system
        types: [python]
        pass_filenames: false
        stages: [pre-push]
```

> **Note on `mutmut`:** mutation tests are expensive (minutes to hours depending on the project). They should not be part of pre-commit hooks. Run them only in CI (`schedule`) or via manual trigger.

---

## GitHub Actions workflow

Create `.github/workflows/quality-gate.yml`:

```yaml
name: Quality Gate

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]
  workflow_dispatch:
  schedule:
    # Nightly mutation tests — every Monday at 03:00 UTC
    - cron: "0 3 * * 1"

jobs:
  lint-and-format:
    name: Lint & Format (ruff)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install ruff
      - run: ruff check src tests
      - run: ruff format --check src tests

  typecheck:
    name: Typecheck (ty)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install ty
      - run: ty check src

  deadcode:
    name: Dead Code (vulture)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install vulture
      - run: vulture src tests

  duplicate:
    name: Duplicate Code (lizard)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install lizard
      - run: lizard -Eduplicate src/

  complexity:
    name: Complexity & Maintainability (radon)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install radon
      # Empty output means all modules are at grade A or B ✓
      - name: Maintainability Index (MI ≥ B)
        run: radon mi -s -n B -m 65 src/
      - name: Halstead Metrics
        run: radon hal src/

  security:
    name: Dependency Security (pip-audit)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install pip-audit
      - run: pip-audit

  tests:
    name: Tests & Coverage (pytest)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install -e . && pip install pytest pytest-cov
      - run: pytest -v --cov=src --cov-report=xml --cov-fail-under=80
      - uses: codecov/codecov-action@v4
        if: always()
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
          fail_ci_if_error: false

  mutation-tests:
    name: Mutation Tests (mutmut)
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install mutmut pytest && pip install -e .
      - run: mutmut run
      - name: Show results
        if: always()
        run: mutmut results
```

---

## About `radon` and `lizard`

### radon

`radon` has **no built-in failure exit-code** — it only reports metrics. The strategy used here is:

- `radon cc -s -n C src/` → shows only functions with cyclomatic complexity grade C or worse. **Empty output = passed.**
- `radon mi -s -n B -m 65 src/` → shows only modules with MI below grade B (< 65). **Empty output = passed.**
- `radon hal src/` → shows Halstead metrics for reference (volume, difficulty, estimated effort).

To enforce failure in CI, pipe the output and check whether it is empty:

```bash
output=$(radon mi -n B -m 65 src/); [ -z "$output" ] || (echo "$output" && exit 1)
```

### lizard

`lizard -Eduplicate src/` reports duplicate code blocks and exits 0 by default. Review the **Total duplicate rate** in the output — any non-zero value warrants inspection.

To fail the build when duplicates are found, check the output:

```bash
output=$(lizard -Eduplicate src/ 2>&1); echo "$output"; echo "$output" | grep -q "Total duplicate rate: 0.00%" || exit 1
```

---

## Keeping local and CI in sync

1. **Pin versions**: use a fixed `rev:` in pre-commit and the same versions in `pyproject.toml` to guarantee identical behaviour.
2. **CI can also run pre-commit**: add a job with `uses: pre-commit/action@v3.0.1` to centralise all hook logic in one place.
3. **Commit vs push stages**: fast checks (lint, typecheck) run on `commit`; slow checks (full pytest) run on `push`. CI always runs everything.
