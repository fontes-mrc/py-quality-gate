## THIS PROJECT
PYTHON PROJECT. MODERN STACK. ZERO SLOP TOLERANCE.

## TOOLS WE USE
| Tool          | Job                              |
|---------------|----------------------------------|
| `ruff`        | LINT + FORMAT (ALL-IN-ONE)       |
| `ty`          | TYPE CHECK (FAST)                |
| `radon`       | COMPLEXITY (CC + MAINTAIN INDEX) |
| `vulture`     | DEAD CODE HUNTER                 |
| `lizard`      | DUPLICATE CODE DETECTOR          |
| `pip-audit`   | DEPENDENCY SECURITY              |
| `pytest`      | UNIT TESTS                       |
| `mutmut`      | KILL MUTANTS (QUALITY GATE)      |

## COMMANDS FOR AGENT (MAKEFILE)
```
make lint         # ruff check
make format       # ruff format
make typecheck    # ty check
make deadcode     # vulture
make security     # pip-audit
make test         # pytest + coverage
make complexity   # radon cc + mi
make duplicate    # lizard -Eduplicate
make mutation     # mutmut run (SLOW, NIGHTLY CI)
```
AGENT MUST RUN `make lint format typecheck deadcode security test complexity duplicate` BEFORE COMMIT.

## AGENT WORKFLOW

### LAW 1: PLAN FIRST, CODE LATER
- **NO CODE WITHOUT SPEC.** Write `.agents/SPEC.md` first. What? Why? How?
- Split task into **tiny pieces**. One function = one job.
- Show spec to human. Get **approval**.
- Only then: **code**.

### LAW 2: CODE STYLE – ZERO TOLERANCE
- **Ruff decides.** No argue. It runs as pre-commit.
- **Type EVERYTHING.** No `Any`. Use `ty` to check.
- **No `print`.** Use `logging`.
- **No `import *`.** Explicit imports only.
- **No magic strings/numbers.** Use constants or enums.
- **One class/function per file?** Only if big. Group small helpers.

### LAW 3: FUNCTIONS – SIMPLE & STUPID
- Max 10 complexity (McCabe). Ruff enforces.
- Max 50 lines. If longer, break.
- **Single responsibility.** Do one thing well.
- Use `dataclass`, `pydantic` for data, not dicts.

### LAW 4: NO DEAD CODE, NO DUPLICATES
- **Vulture** catches dead code. Remove it.
- **lizard** catches copy-paste. DRY or explain why.

### LAW 5: TESTS – REAL TESTS, NOT FAKE
- Coverage must be **80%+** (pytest-cov). But coverage alone means nothing.
- **Mutmut must kill mutants.** If mutant survive, test weak. Fix it.
- Test behavior, not implementation. One assert per concept.
- Use `pytest.mark.parametrize` for edge cases.
- Mock external world, not own code.

#### 5A. AAA. ALWAYS. NO EXCEPTIONS.
Every test must have **three and only three blocks**:
```
# Arrange  – build inputs, mocks, fixtures
# Act      – call the ONE thing under test
# Assert   – verify outcome
```
- **No arrange inside assert.** No act inside arrange. Keep blocks clean.
- One concept per test. If you need two `# Act`, you need two tests.

#### 5B. ISOLATION. TESTS DO NOT TALK TO EACH OTHER.
- **No shared mutable state.** Use `tmp_path`, `monkeypatch`, fixtures.
- **No order dependency.** Every test must pass alone (`pytest -k test_name`).
- **No global side effects.** Patch env vars, files, clocks — restore after.
- External world (network, disk, process) → **mock it or use tmp_path**.
- Own code → **never mock**. Test the real thing.

#### 5C. TEST TYPES. KNOW WHAT YOU ARE WRITING.
| Type            | What it tests                          | Where it lives          | Speed   |
|-----------------|----------------------------------------|-------------------------|---------|
| **Unit**        | One function/class, no I/O             | `tests/test_*.py`       | Fast    |
| **Integration** | Two+ modules wired together            | `tests/test_*.py`       | Medium  |
| **Behavioral**  | CLI tool / subprocess / system command | `tests/test_*_behavior.py` | Slow |

- **Unit tests: default.** Every new function gets unit tests first.
- **Integration tests: only when units are not enough.** Real wiring, no mocks.
- **Behavioral tests: subprocess only.** Validate CLI tools end-to-end. Use `subprocess.run`. No shell=True.
- **Label your test class.** `TestAdd` = unit. `TestPipeline` = integration. `TestRuffBehavior` = behavioral.
- Do not mix types inside one class.

### LAW 6: SECURITY
- `pip-audit` on every push. Fix vulnerabilities.
- Never commit secrets.
- Bandit rules inside Ruff catch XSS, SQL injection, etc. Heed them.

### LAW 7: COMPLEXITY
- `radon mi` must be **grade B or better**. If degrade, refactor.
- `radon cc` reports high complexity per function. Fix worst ones.
- Run `make complexity`. If trend up, team must refactor.

**FAILURE = NO COMMIT. NO PUSH.**

## FINAL WARNING FOR AGENTS
- **You are a tool.** Follow these rules exactly.
- **No cowboy coding.** No “clever” tricks.
- **Keep code boring.** Boring is maintainable.
- **If unsure, ask human.** Do not guess.

KEEP CODE CLEAN, AGENT.
