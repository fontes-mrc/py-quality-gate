"""Input validators for numeric operations.

This module is intentionally independent from ``py_quality_gate.operations``
to demonstrate an import-linter architectural contract.
"""


def is_number(value: object) -> bool:
    """Check whether a value is a numeric type (int or float).

    Args:
        value: The value to inspect.

    Returns:
        True if value is an int or float, False otherwise.
    """
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def assert_non_zero(value: float) -> None:
    """Assert that a numeric value is not zero.

    Args:
        value: The value to validate.

    Raises:
        ValueError: If value equals zero.
    """
    if value == 0:
        raise ValueError(f"Expected a non-zero value, got {value!r}.")
