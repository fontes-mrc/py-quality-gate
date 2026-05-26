"""Basic arithmetic operations with full type annotations."""


def add(a: float, b: float) -> float:
    """Return the sum of two numbers.

    Args:
        a: First operand.
        b: Second operand.

    Returns:
        The result of a + b.
    """
    return a + b


def subtract(a: float, b: float) -> float:
    """Return the difference between two numbers.

    Args:
        a: Minuend.
        b: Subtrahend.

    Returns:
        The result of a - b.
    """
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of two numbers.

    Args:
        a: First factor.
        b: Second factor.

    Returns:
        The result of a * b.
    """
    return a * b


def divide(a: float, b: float) -> float:
    """Return the quotient of two numbers.

    Args:
        a: Dividend.
        b: Divisor. Must not be zero.

    Returns:
        The result of a / b.

    Raises:
        ValueError: If b is zero.
    """
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return a / b
