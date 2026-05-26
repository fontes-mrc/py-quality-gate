"""Tests for py_quality_gate.operations."""

import pytest

from py_quality_gate.operations import add, divide, multiply, subtract


class TestAdd:
    """Tests for the add function."""

    def test_integers(self) -> None:
        """Add two positive integers."""
        assert add(2, 3) == 5

    def test_floats(self) -> None:
        """Add two floats."""
        assert add(1.5, 2.5) == 4.0

    def test_negative(self) -> None:
        """Add a positive and a negative number."""
        assert add(10, -3) == 7

    def test_zeros(self) -> None:
        """Add two zeros."""
        assert add(0, 0) == 0


class TestSubtract:
    """Tests for the subtract function."""

    def test_positive_result(self) -> None:
        """Subtract resulting in a positive value."""
        assert subtract(10, 4) == 6

    def test_negative_result(self) -> None:
        """Subtract resulting in a negative value."""
        assert subtract(3, 7) == -4

    def test_same_values(self) -> None:
        """Subtract equal values yields zero."""
        assert subtract(5, 5) == 0


class TestMultiply:
    """Tests for the multiply function."""

    def test_positive(self) -> None:
        """Multiply two positive numbers."""
        assert multiply(3, 4) == 12

    def test_by_zero(self) -> None:
        """Multiply by zero yields zero."""
        assert multiply(99, 0) == 0

    def test_negative(self) -> None:
        """Multiply by a negative number."""
        assert multiply(5, -2) == -10


class TestDivide:
    """Tests for the divide function."""

    def test_exact(self) -> None:
        """Divide with exact result."""
        assert divide(10, 2) == 5.0

    def test_float_result(self) -> None:
        """Divide resulting in a float."""
        assert divide(7, 2) == 3.5

    def test_negative_divisor(self) -> None:
        """Divide by a negative number."""
        assert divide(9, -3) == -3.0

    def test_division_by_zero_raises(self) -> None:
        """Dividing by zero raises ValueError."""
        with pytest.raises(ValueError, match="Division by zero"):
            divide(5, 0)
