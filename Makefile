PYTHON = python
RUFF = ruff
TY = ty
VULTURE = vulture
MUTMUT = mutmut
PIP_AUDIT = pip-audit
PYTEST = pytest
RADON = radon
LIZARD = lizard

SRC_DIR = src
TESTS_DIR = tests

.PHONY: all lint format typecheck deadcode test security mutation complexity duplicate maintainability halstead

all: lint format typecheck deadcode test security complexity halstead duplicate

lint:
	$(RUFF) check $(SRC_DIR) $(TESTS_DIR)

format:
	$(RUFF) format $(SRC_DIR) $(TESTS_DIR)

typecheck:
	$(TY) check $(SRC_DIR)

deadcode:
	$(VULTURE) $(SRC_DIR) $(TESTS_DIR)

maintainability:
	$(RADON) mi -s -n B src/

halstead:
	$(RADON) hal src/

complexity:
	$(RADON) cc -s -n C $(SRC_DIR)
	$(RADON) mi -s -n B $(SRC_DIR)

duplicate:
	$(LIZARD) -Eduplicate $(SRC_DIR)

security:
	$(PIP_AUDIT)

test:
	$(PYTEST)

mutation:
	$(MUTMUT) run