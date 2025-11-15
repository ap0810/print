"""Tests for symbol mapping layer (sym_6b.py).

This module tests the bijective mapping between the 40-symbol alphabet
and integer values [0, 39], including:
- Character-to-integer mapping correctness
- Unknown character handling
- Bijection property (round-trip conversion)
- Mapping validation and specification compliance
"""

import pytest

from src.encoding.sym_6b import (
    CHAR_TO_INT,
    INT_TO_CHAR,
    char_to_int,
    decode_symbols,
    encode_symbols,
    int_to_char,
    validate_mapping,
)


class TestCharacterToIntegerMapping:
    """Test character-to-integer mapping functions."""

    def test_all_40_characters_map_correctly(self):
        """Test that all 40 supported characters map to correct integers."""
        # Expected mappings per specification (4×10 grid)
        expected_mappings = {
            # Row 0: Digits with wrap (1→1, 2→2, ..., 9→9, 0→0)
            "1": 1,
            "2": 2,
            "3": 3,
            "4": 4,
            "5": 5,
            "6": 6,
            "7": 7,
            "8": 8,
            "9": 9,
            "0": 0,
            # Row 1: A-J (10-19)
            "A": 10,
            "B": 11,
            "C": 12,
            "D": 13,
            "E": 14,
            "F": 15,
            "G": 16,
            "H": 17,
            "I": 18,
            "J": 19,
            # Row 2: K-T (20-29)
            "K": 20,
            "L": 21,
            "M": 22,
            "N": 23,
            "O": 24,
            "P": 25,
            "Q": 26,
            "R": 27,
            "S": 28,
            "T": 29,
            # Row 3: U-Z, [, ], space, ! (30-39)
            "U": 30,
            "V": 31,
            "W": 32,
            "X": 33,
            "Y": 34,
            "Z": 35,
            "[": 36,
            "]": 37,
            " ": 38,
            "!": 39,
        }

        for char, expected_int in expected_mappings.items():
            actual_int = char_to_int(char)
            assert actual_int == expected_int, (
                f"Character '{char}' should map to {expected_int}, got {actual_int}"
            )

    def test_unknown_characters_map_to_space(self):
        """Test that unknown characters map to space (integer 38)."""
        unknown_chars = ["a", "b", "z", "@", "#", "$", "%", "&", "*", "(", ")", "-", "=", "+"]

        for char in unknown_chars:
            result = char_to_int(char)
            assert result == 38, (
                f"Unknown character '{char}' should map to 38 (space), got {result}"
            )

    def test_bijection_property_char_to_int_to_char(self):
        """Test round-trip conversion: char → int → char preserves identity."""
        # Test all 40 supported characters
        all_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"

        for char in all_chars:
            int_value = char_to_int(char)
            recovered_char = int_to_char(int_value)
            assert recovered_char == char, (
                f"Round-trip failed: '{char}' → {int_value} → '{recovered_char}'"
            )

    def test_bijection_property_int_to_char_to_int(self):
        """Test round-trip conversion: int → char → int preserves identity."""
        for int_value in range(40):
            char = int_to_char(int_value)
            recovered_int = char_to_int(char)
            assert recovered_int == int_value, (
                f"Round-trip failed: {int_value} → '{char}' → {recovered_int}"
            )

    def test_encode_symbols_basic(self):
        """Test encode_symbols with basic text."""
        text = "HELLO"
        result = encode_symbols(text)
        expected = [17, 14, 21, 21, 24]  # H=17, E=14, L=21, L=21, O=24
        assert result == expected, f"Expected {expected}, got {result}"

    def test_encode_symbols_with_unknown_chars(self):
        """Test encode_symbols handles unknown characters."""
        text = "Hello"  # lowercase 'e', 'l', 'l', 'o' are unknown
        result = encode_symbols(text)
        # H=17, e→38(space), l→38, l→38, o→38
        expected = [17, 38, 38, 38, 38]
        assert result == expected, f"Expected {expected}, got {result}"

    def test_decode_symbols_basic(self):
        """Test decode_symbols with basic integer list."""
        values = [17, 14, 21, 21, 24]  # H, E, L, L, O
        result = decode_symbols(values)
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_encode_decode_round_trip(self):
        """Test complete round-trip: text → integers → text."""
        test_cases = [
            "HELLO WORLD",
            "PRINT[HELLO WORLD]!",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
            "",  # Empty string
        ]

        for text in test_cases:
            encoded = encode_symbols(text)
            decoded = decode_symbols(encoded)
            assert decoded == text, f"Round-trip failed for '{text}': got '{decoded}'"

    def test_int_to_char_raises_on_invalid_value(self):
        """Test int_to_char raises KeyError for invalid integers."""
        invalid_values = [-1, 40, 41, 100, -100]

        for value in invalid_values:
            with pytest.raises(KeyError):
                int_to_char(value)


class TestMappingValidation:
    """Test mapping validation functions."""

    def test_validate_mapping_executes_successfully(self):
        """Test that validate_mapping() runs without errors."""
        # This should not raise any exceptions
        validate_mapping()

    def test_specification_compliance_4x10_grid(self):
        """Test that mappings comply with 4×10 grid specification."""
        # Verify we have exactly 40 mappings
        assert len(CHAR_TO_INT) == 40, f"Expected 40 character mappings, got {len(CHAR_TO_INT)}"
        assert len(INT_TO_CHAR) == 40, f"Expected 40 integer mappings, got {len(INT_TO_CHAR)}"

        # Verify all integers are in range [0, 39]
        for int_value in INT_TO_CHAR.keys():
            assert 0 <= int_value <= 39, f"Integer {int_value} outside valid range [0, 39]"

        # Verify all integers [0, 39] are present
        expected_ints = set(range(40))
        actual_ints = set(INT_TO_CHAR.keys())
        assert actual_ints == expected_ints, f"Missing integers: {expected_ints - actual_ints}"

    def test_bijection_property_in_mappings(self):
        """Test that CHAR_TO_INT and INT_TO_CHAR form a bijection."""
        # Forward then reverse should give identity
        for char, int_value in CHAR_TO_INT.items():
            assert INT_TO_CHAR[int_value] == char, (
                f"Bijection violation: '{char}' → {int_value} → '{INT_TO_CHAR[int_value]}'"
            )

        # Reverse then forward should give identity
        for int_value, char in INT_TO_CHAR.items():
            assert CHAR_TO_INT[char] == int_value, (
                f"Bijection violation: {int_value} → '{char}' → {CHAR_TO_INT[char]}"
            )

    def test_all_characters_unique(self):
        """Test that all characters map to unique integers."""
        int_values = list(CHAR_TO_INT.values())
        assert len(int_values) == len(set(int_values)), (
            "Duplicate integer values found in CHAR_TO_INT"
        )

    def test_all_integers_unique(self):
        """Test that all integers map to unique characters."""
        chars = list(INT_TO_CHAR.values())
        assert len(chars) == len(set(chars)), "Duplicate characters found in INT_TO_CHAR"

    def test_specification_example_print_hello_world(self):
        """Test the canonical specification example."""
        text = "PRINT[HELLO WORLD]!"
        encoded = encode_symbols(text)
        decoded = decode_symbols(encoded)

        assert decoded == text, f"Specification example failed: '{text}' → '{decoded}'"

        # Verify specific character mappings from the example
        assert char_to_int("P") == 25
        assert char_to_int("R") == 27
        assert char_to_int("I") == 18
        assert char_to_int("N") == 23
        assert char_to_int("T") == 29
        assert char_to_int("[") == 36
        assert char_to_int("]") == 37
        assert char_to_int("!") == 39
