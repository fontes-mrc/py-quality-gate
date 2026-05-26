"""Tests for py_quality_gate.validators."""

import pytest

from py_quality_gate.validators import assert_non_zero, is_number


class TestIsNumber:
    """Tests for the is_number function."""

    def test_int_is_number(self) -> None:
        """Integers are numbers."""
        assert is_number(42) is True

    def test_float_is_number(self) -> None:
        """Floats are numbers."""
        assert is_number(3.14) is True

    def test_negative_float(self) -> None:
        """Negative floats are numbers."""
        assert is_number(-0.5) is True

    def test_bool_is_not_number(self) -> None:
        """Booleans are excluded (bool is a subclass of int)."""
        assert is_number(True) is False
        assert is_number(False) is False

    def test_string_is_not_number(self) -> None:
        """Strings are not numbers."""
        assert is_number("42") is False

    def test_none_is_not_number(self) -> None:
        """None is not a number."""
        assert is_number(None) is False

    def test_list_is_not_number(self) -> None:
        """Lists are not numbers."""
        assert is_number([1, 2]) is False


class TestAssertNonZero:
    """Tests for the assert_non_zero function."""

    def test_positive_passes(self) -> None:
        """Positive value does not raise."""
        assert_non_zero(5.0)  # no exception expected

    def test_negative_passes(self) -> None:
        """Negative value does not raise."""
        assert_non_zero(-3.0)

    def test_zero_raises(self) -> None:
        """Zero raises ValueError."""
        with pytest.raises(ValueError, match="non-zero"):
            assert_non_zero(0)

    def test_zero_float_raises(self) -> None:
        """Float zero raises ValueError."""
        with pytest.raises(ValueError, match="non-zero"):
            assert_non_zero(0.0)
