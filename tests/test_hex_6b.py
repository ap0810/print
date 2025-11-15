"""Tests for hexadecimal code layer (hex_6b.py).

This module tests the human-readable hex code representation (xNN format)
for debugging and inspection, including:
- Text-to-hex conversion
- Hex-to-text conversion
- xNN format compliance
- Round-trip property
- Format validation
"""

import pytest

from src.encoding.hex_6b import (
    decode_from_hex,
    encode_to_hex,
    hex_to_int,
    int_to_hex,
)


class TestHexEncoding:
    """Test hex encoding functions (subtask 9.1)."""

    def test_text_to_hex_conversion_basic(self):
        """Test basic text-to-hex conversion."""
        text = "HELLO"
        result = encode_to_hex(text)
        # H=17=0x11, E=14=0x0e, L=21=0x15, L=21=0x15, O=24=0x18
        expected = "x11 x0e x15 x15 x18"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_text_to_hex_conversion_digits(self):
        """Test text-to-hex conversion with digits."""
        text = "1234567890"
        result = encode_to_hex(text)
        # 1=1=0x01, 2=2=0x02, ..., 9=9=0x09, 0=0=0x00
        expected = "x01 x02 x03 x04 x05 x06 x07 x08 x09 x00"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_text_to_hex_conversion_special_chars(self):
        """Test text-to-hex conversion with special characters."""
        text = "[] !"
        result = encode_to_hex(text)
        # [=36=0x24, ]=37=0x25, space=38=0x26, !=39=0x27
        expected = "x24 x25 x26 x27"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_xnn_format_compliance(self):
        """Test that all hex codes follow xNN format."""
        text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789[] !"
        result = encode_to_hex(text)
        hex_codes = result.split()

        for code in hex_codes:
            # Each code should start with 'x'
            assert code.startswith("x"), f"Hex code '{code}' doesn't start with 'x'"
            # Each code should be exactly 3 characters (x + 2 hex digits)
            assert len(code) == 3, f"Hex code '{code}' is not 3 characters"
            # The two hex digits should be valid hex
            hex_part = code[1:]
            try:
                int(hex_part, 16)
            except ValueError:
                pytest.fail(f"Hex code '{code}' has invalid hex digits '{hex_part}'")

    def test_specification_example_print_hello_world(self):
        """Test specification example: 'PRINT[HELLO WORLD]!'"""
        text = "PRINT[HELLO WORLD]!"
        result = encode_to_hex(text)

        # Expected values from specification:
        # P=25=0x19, R=27=0x1b, I=18=0x12, N=23=0x17, T=29=0x1d
        # [=36=0x24, H=17=0x11, E=14=0x0e, L=21=0x15, L=21=0x15, O=24=0x18
        # space=38=0x26, W=32=0x20, O=24=0x18, R=27=0x1b, L=21=0x15, D=13=0x0d
        # ]=37=0x25, !=39=0x27
        expected = "x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_int_to_hex_boundary_values(self):
        """Test int_to_hex with boundary values."""
        # Test minimum value
        assert int_to_hex(0) == "x00"
        # Test maximum value
        assert int_to_hex(39) == "x27"
        # Test some middle values
        assert int_to_hex(10) == "x0a"
        assert int_to_hex(20) == "x14"
        assert int_to_hex(30) == "x1e"

    def test_int_to_hex_raises_on_invalid_value(self):
        """Test int_to_hex raises ValueError for invalid integers."""
        invalid_values = [-1, 40, 41, 100, -100]

        for value in invalid_values:
            with pytest.raises(ValueError, match="outside valid range"):
                int_to_hex(value)

    def test_encode_to_hex_empty_string(self):
        """Test encode_to_hex with empty string."""
        result = encode_to_hex("")
        assert result == "", f"Expected empty string, got '{result}'"

    def test_encode_to_hex_single_character(self):
        """Test encode_to_hex with single character."""
        result = encode_to_hex("A")
        expected = "x0a"  # A=10=0x0a
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_encode_to_hex_unknown_characters(self):
        """Test encode_to_hex handles unknown characters (maps to space)."""
        text = "Hello"  # lowercase letters are unknown
        result = encode_to_hex(text)
        # H=17=0x11, e→38=0x26, l→38=0x26, l→38=0x26, o→38=0x26
        expected = "x11 x26 x26 x26 x26"
        assert result == expected, f"Expected '{expected}', got '{result}'"


class TestHexDecoding:
    """Test hex decoding functions (subtask 9.2)."""

    def test_hex_to_text_conversion_basic(self):
        """Test basic hex-to-text conversion."""
        hex_string = "x11 x0e x15 x15 x18"
        result = decode_from_hex(hex_string)
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_hex_to_text_conversion_digits(self):
        """Test hex-to-text conversion with digits."""
        hex_string = "x01 x02 x03 x04 x05 x06 x07 x08 x09 x00"
        result = decode_from_hex(hex_string)
        expected = "1234567890"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_hex_to_text_conversion_special_chars(self):
        """Test hex-to-text conversion with special characters."""
        hex_string = "x24 x25 x26 x27"
        result = decode_from_hex(hex_string)
        expected = "[] !"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_round_trip_property_basic(self):
        """Test round-trip property: text → hex → text."""
        test_cases = [
            "HELLO",
            "WORLD",
            "PRINT",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
            "",  # Empty string
        ]

        for text in test_cases:
            encoded = encode_to_hex(text)
            decoded = decode_from_hex(encoded)
            assert decoded == text, f"Round-trip failed for '{text}': got '{decoded}'"

    def test_round_trip_property_specification_example(self):
        """Test round-trip with specification example."""
        text = "PRINT[HELLO WORLD]!"
        encoded = encode_to_hex(text)
        decoded = decode_from_hex(encoded)
        assert decoded == text, (
            f"Round-trip failed for specification example: '{text}' → '{decoded}'"
        )

    def test_hex_to_int_valid_codes(self):
        """Test hex_to_int with valid hex codes."""
        assert hex_to_int("x00") == 0
        assert hex_to_int("x0a") == 10
        assert hex_to_int("x14") == 20
        assert hex_to_int("x1e") == 30
        assert hex_to_int("x27") == 39

    def test_format_validation_invalid_prefix(self):
        """Test format validation rejects codes without 'x' prefix."""
        invalid_codes = ["00", "a00", "y00", "X00"]

        for code in invalid_codes:
            with pytest.raises(ValueError, match="Invalid hex code format"):
                hex_to_int(code)

    def test_format_validation_invalid_length(self):
        """Test format validation rejects codes with wrong length."""
        invalid_codes = ["x0", "x000", "x", "x1"]

        for code in invalid_codes:
            with pytest.raises(ValueError, match="Invalid hex code format"):
                hex_to_int(code)

    def test_format_validation_non_hex_digits(self):
        """Test format validation rejects non-hex digits."""
        invalid_codes = ["xgg", "xzz", "x!!", "x  "]

        for code in invalid_codes:
            with pytest.raises(ValueError, match="Invalid hex code format"):
                hex_to_int(code)

    def test_format_validation_out_of_range(self):
        """Test format validation rejects values > 39."""
        invalid_codes = ["x28", "x29", "x30", "xff"]

        for code in invalid_codes:
            with pytest.raises(ValueError, match="outside valid range"):
                hex_to_int(code)

    def test_decode_from_hex_empty_string(self):
        """Test decode_from_hex with empty string."""
        result = decode_from_hex("")
        assert result == "", f"Expected empty string, got '{result}'"

    def test_decode_from_hex_whitespace_only(self):
        """Test decode_from_hex with whitespace only."""
        result = decode_from_hex("   ")
        assert result == "", f"Expected empty string, got '{result}'"

    def test_decode_from_hex_single_code(self):
        """Test decode_from_hex with single hex code."""
        result = decode_from_hex("x0a")
        expected = "A"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_decode_from_hex_multiple_spaces(self):
        """Test decode_from_hex handles multiple spaces between codes."""
        hex_string = "x11  x0e   x15"  # Multiple spaces
        result = decode_from_hex(hex_string)
        expected = "HEL"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_decode_from_hex_invalid_code_raises(self):
        """Test decode_from_hex raises on invalid hex code."""
        invalid_strings = [
            "x11 x0e invalid",
            "x11 x99 x15",  # x99 out of range
            "x11 00 x15",  # Missing 'x' prefix
        ]

        for hex_string in invalid_strings:
            with pytest.raises(ValueError):
                decode_from_hex(hex_string)


class TestHexLayerIntegration:
    """Test integration between hex layer and symbol layer."""

    def test_hex_layer_consistency_with_symbol_layer(self):
        """Test that hex layer produces same results as symbol layer."""
        from src.encoding.sym_6b import encode_symbols

        text = "PRINT[HELLO WORLD]!"

        # Encode using both layers
        hex_encoded = encode_to_hex(text)
        sym_encoded = encode_symbols(text)

        # Decode hex to get integers
        hex_codes = hex_encoded.split()
        hex_integers = [hex_to_int(code) for code in hex_codes]

        # Both should produce same integer sequence
        assert hex_integers == sym_encoded, (
            f"Hex layer integers {hex_integers} don't match symbol layer {sym_encoded}"
        )

    def test_all_40_characters_encode_decode(self):
        """Test that all 40 characters can be encoded and decoded via hex."""
        all_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"

        encoded = encode_to_hex(all_chars)
        decoded = decode_from_hex(encoded)

        assert decoded == all_chars, (
            f"Round-trip failed for all characters: '{all_chars}' → '{decoded}'"
        )
