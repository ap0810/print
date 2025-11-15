"""Tests for integer sequence layer (int_6b.py).

This module tests the integer sequence interface, which provides a thin wrapper
around the symbol layer for users who think in terms of integer sequences.
Tests verify:
- Text-to-integers conversion
- Integers-to-text conversion
- Range validation (0-39)
- Layer equivalence with sym_6b
- Length preservation
"""

import pytest

from src.encoding import sym_6b
from src.encoding.int_6b import (
    ints_to_text,
    text_to_ints,
    validate_int_range,
)


class TestIntegerConversion:
    """Test integer conversion functions."""

    def test_text_to_ints_basic(self):
        """Test text-to-integers conversion with basic text."""
        text = "HELLO"
        result = text_to_ints(text)
        expected = [17, 14, 21, 21, 24]  # H=17, E=14, L=21, L=21, O=24
        assert result == expected, f"Expected {expected}, got {result}"

    def test_text_to_ints_with_digits(self):
        """Test text-to-integers conversion with digits."""
        text = "1234567890"
        result = text_to_ints(text)
        expected = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]
        assert result == expected, f"Expected {expected}, got {result}"

    def test_text_to_ints_with_symbols(self):
        """Test text-to-integers conversion with special symbols."""
        text = "[] !"
        result = text_to_ints(text)
        expected = [36, 37, 38, 39]  # [=36, ]=37, space=38, !=39
        assert result == expected, f"Expected {expected}, got {result}"

    def test_text_to_ints_specification_example(self):
        """Test text-to-integers with specification example."""
        text = "PRINT[HELLO WORLD]!"
        result = text_to_ints(text)
        # P=25, R=27, I=18, N=23, T=29, [=36, H=17, E=14, L=21, L=21, O=24,
        # space=38, W=32, O=24, R=27, L=21, D=13, ]=37, !=39
        expected = [25, 27, 18, 23, 29, 36, 17, 14, 21, 21, 24, 38, 32, 24, 27, 21, 13, 37, 39]
        assert result == expected, f"Expected {expected}, got {result}"

    def test_text_to_ints_empty_string(self):
        """Test text-to-integers with empty string."""
        text = ""
        result = text_to_ints(text)
        expected = []
        assert result == expected, f"Expected {expected}, got {result}"

    def test_ints_to_text_basic(self):
        """Test integers-to-text conversion with basic integers."""
        values = [17, 14, 21, 21, 24]  # H, E, L, L, O
        result = ints_to_text(values)
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_ints_to_text_with_all_ranges(self):
        """Test integers-to-text with values from all ranges."""
        # Test boundary values: 0, 10, 20, 30, 39
        values = [0, 10, 20, 30, 39]  # 0=0, A=10, K=20, U=30, !=39
        result = ints_to_text(values)
        expected = "0AKU!"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_ints_to_text_empty_list(self):
        """Test integers-to-text with empty list."""
        values = []
        result = ints_to_text(values)
        expected = ""
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_ints_to_text_raises_on_invalid_value(self):
        """Test integers-to-text raises KeyError for invalid integers."""
        invalid_cases = [
            [-1],
            [40],
            [0, 10, 40],
            [100],
            [-100],
        ]

        for values in invalid_cases:
            with pytest.raises(KeyError):
                ints_to_text(values)

    def test_round_trip_text_to_ints_to_text(self):
        """Test complete round-trip: text → integers → text."""
        test_cases = [
            "HELLO WORLD",
            "PRINT[HELLO WORLD]!",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
            "",  # Empty string
            "ABC123XYZ",
        ]

        for text in test_cases:
            ints = text_to_ints(text)
            recovered = ints_to_text(ints)
            assert recovered == text, f"Round-trip failed for '{text}': got '{recovered}'"

    def test_validate_int_range_valid_values(self):
        """Test validate_int_range with valid values."""
        valid_cases = [
            [0],
            [39],
            [0, 10, 20, 30, 39],
            [17, 14, 21, 21, 24],
            [],  # Empty list is valid
            list(range(40)),  # All valid values
        ]

        for values in valid_cases:
            result = validate_int_range(values)
            assert result is True, f"Expected True for valid values {values}, got {result}"

    def test_validate_int_range_invalid_values(self):
        """Test validate_int_range with invalid values."""
        invalid_cases = [
            [-1],
            [40],
            [0, 10, 40],
            [0, -1, 10],
            [100],
            [-100],
            [0, 10, 20, 30, 39, 40],
        ]

        for values in invalid_cases:
            result = validate_int_range(values)
            assert result is False, f"Expected False for invalid values {values}, got {result}"


class TestLayerEquivalence:
    """Test that int_6b produces same results as sym_6b."""

    def test_text_to_ints_matches_encode_symbols(self):
        """Verify text_to_ints produces same results as sym_6b.encode_symbols."""
        test_cases = [
            "HELLO",
            "WORLD",
            "PRINT[HELLO WORLD]!",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
            "",
        ]

        for text in test_cases:
            int_6b_result = text_to_ints(text)
            sym_6b_result = sym_6b.encode_symbols(text)
            assert int_6b_result == sym_6b_result, (
                f"Layer mismatch for '{text}': int_6b={int_6b_result}, sym_6b={sym_6b_result}"
            )

    def test_ints_to_text_matches_decode_symbols(self):
        """Verify ints_to_text produces same results as sym_6b.decode_symbols."""
        test_cases = [
            [17, 14, 21, 21, 24],  # HELLO
            [32, 24, 27, 21, 13],  # WORLD
            [0, 10, 20, 30, 39],  # 0AKU!
            [],  # Empty
            list(range(40)),  # All values
        ]

        for values in test_cases:
            int_6b_result = ints_to_text(values)
            sym_6b_result = sym_6b.decode_symbols(values)
            assert int_6b_result == sym_6b_result, (
                f"Layer mismatch for {values}: int_6b='{int_6b_result}', sym_6b='{sym_6b_result}'"
            )

    def test_length_preservation_text_to_ints(self):
        """Test that text_to_ints preserves input length."""
        test_cases = [
            "",
            "A",
            "HELLO",
            "PRINT[HELLO WORLD]!",
            "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !",
        ]

        for text in test_cases:
            result = text_to_ints(text)
            assert len(result) == len(text), (
                f"Length mismatch for '{text}': input={len(text)}, output={len(result)}"
            )

    def test_length_preservation_ints_to_text(self):
        """Test that ints_to_text preserves input length."""
        test_cases = [
            [],
            [0],
            [17, 14, 21, 21, 24],
            list(range(40)),
        ]

        for values in test_cases:
            result = ints_to_text(values)
            assert len(result) == len(values), (
                f"Length mismatch for {values}: input={len(values)}, output={len(result)}"
            )

    def test_consistency_across_layers(self):
        """Test that both layers maintain consistency for complex operations."""
        text = "PRINT[HELLO WORLD]!"

        # Convert using int_6b
        ints_via_int_6b = text_to_ints(text)
        text_via_int_6b = ints_to_text(ints_via_int_6b)

        # Convert using sym_6b
        ints_via_sym_6b = sym_6b.encode_symbols(text)
        text_via_sym_6b = sym_6b.decode_symbols(ints_via_sym_6b)

        # Both should produce identical results
        assert ints_via_int_6b == ints_via_sym_6b, (
            f"Integer sequences differ: int_6b={ints_via_int_6b}, sym_6b={ints_via_sym_6b}"
        )
        assert text_via_int_6b == text_via_sym_6b, (
            f"Decoded text differs: int_6b='{text_via_int_6b}', sym_6b='{text_via_sym_6b}'"
        )
        assert text_via_int_6b == text, (
            f"Round-trip failed: original='{text}', recovered='{text_via_int_6b}'"
        )
