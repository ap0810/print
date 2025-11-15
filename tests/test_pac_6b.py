"""Tests for 6-bit binary packing layer (pac_6b.py).

This module tests the performance-critical 6-bit binary packing algorithm,
which achieves ~25% size reduction by packing integer values (0-39) into
6 bits each instead of 8 bits (full bytes). Tests verify:
- pack_6bit() with known inputs
- Binary format compliance (count prefix)
- Edge cases: empty input, single value, 255 values
- unpack_6bit() with known packed data
- Round-trip property
- Count-based termination
"""

import pytest

from src.encoding.pac_6b import (
    pack_6bit,
    pack_text,
    unpack_6bit,
    unpack_text,
)


class TestPackingAlgorithm:
    """Test packing algorithm (subtask 11.1)."""

    def test_pack_6bit_with_known_input_basic(self):
        """Test pack_6bit() with known basic input."""
        # Test case from design document: [25, 27, 18]
        # Binary: 011001 011011 010010 (6 bits each, 18 bits total)
        # Packed: 01100101 10110100 10000000 (3 bytes, 6 bits padding)
        # Output: [3, 0x65, 0xB4, 0x80]
        values = [25, 27, 18]
        result = pack_6bit(values)
        expected = bytes([3, 0x65, 0xB4, 0x80])
        assert result == expected, f"Expected {expected.hex()}, got {result.hex()}"

    def test_pack_6bit_with_known_input_hello(self):
        """Test pack_6bit() with HELLO."""
        # H=17, E=14, L=21, L=21, O=24
        values = [17, 14, 21, 21, 24]
        result = pack_6bit(values)

        # Verify count prefix
        assert result[0] == 5, f"Expected count=5, got {result[0]}"

        # Verify we can unpack it correctly
        unpacked = unpack_6bit(result)
        assert unpacked == values, f"Unpacking failed: expected {values}, got {unpacked}"

    def test_pack_6bit_single_value(self):
        """Test pack_6bit() with single value."""
        values = [10]
        result = pack_6bit(values)

        # Count should be 1
        assert result[0] == 1, f"Expected count=1, got {result[0]}"

        # Should have at least 2 bytes (count + 1 byte for 6 bits)
        assert len(result) >= 2, f"Expected at least 2 bytes, got {len(result)}"

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == values, f"Unpacking failed: expected {values}, got {unpacked}"

    def test_pack_6bit_empty_input(self):
        """Test pack_6bit() with empty input."""
        values = []
        result = pack_6bit(values)

        # Should have count byte = 0
        assert len(result) == 1, f"Expected 1 byte, got {len(result)}"
        assert result[0] == 0, f"Expected count=0, got {result[0]}"

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == [], f"Expected empty list, got {unpacked}"

    def test_pack_6bit_255_values(self):
        """Test pack_6bit() with maximum 255 values."""
        # Create 255 values (cycling through 0-39)
        values = [i % 40 for i in range(255)]
        result = pack_6bit(values)

        # Count should be 255
        assert result[0] == 255, f"Expected count=255, got {result[0]}"

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == values, "Unpacking failed for 255 values"

    def test_pack_6bit_raises_on_too_many_values(self):
        """Test pack_6bit() raises ValueError when input exceeds 255 values."""
        values = [0] * 256
        with pytest.raises(ValueError, match="Cannot pack more than 255 values"):
            pack_6bit(values)

    def test_pack_6bit_raises_on_negative_value(self):
        """Test pack_6bit() raises ValueError for negative values."""
        values = [10, -1, 20]
        with pytest.raises(ValueError, match="out of 6-bit range"):
            pack_6bit(values)

    def test_pack_6bit_raises_on_value_too_large(self):
        """Test pack_6bit() raises ValueError for values > 63."""
        values = [10, 64, 20]
        with pytest.raises(ValueError, match="out of 6-bit range"):
            pack_6bit(values)

    def test_binary_format_count_prefix(self):
        """Test binary format compliance: first byte stores count."""
        test_cases = [
            ([], 0),
            ([10], 1),
            ([10, 20], 2),
            ([10, 20, 30], 3),
            (list(range(40)), 40),
            ([0] * 100, 100),
        ]

        for values, expected_count in test_cases:
            result = pack_6bit(values)
            actual_count = result[0]
            assert actual_count == expected_count, (
                f"Count mismatch for {len(values)} values: "
                f"expected {expected_count}, got {actual_count}"
            )

    def test_binary_format_self_describing(self):
        """Test that packed format is self-describing (no external length needed)."""
        values = [25, 27, 18, 10, 20, 30]
        packed = pack_6bit(values)

        # Should be able to unpack without knowing original length
        unpacked = unpack_6bit(packed)
        assert unpacked == values, (
            f"Self-describing format failed: expected {values}, got {unpacked}"
        )

    def test_packing_compression_ratio(self):
        """Test that 6-bit packing achieves expected compression ratio."""
        # For 40 values, we expect:
        # - Uncompressed: 40 bytes (1 byte per value)
        # - Compressed: 1 (count) + ceil(40 * 6 / 8) = 1 + 30 = 31 bytes
        # - Compression ratio: 31/40 = 0.775 ≈ 0.75
        values = list(range(40))
        packed = pack_6bit(values)

        uncompressed_size = len(values)  # 1 byte per value
        compressed_size = len(packed)
        compression_ratio = compressed_size / uncompressed_size

        # Should be approximately 0.75 (allow some tolerance for count byte)
        assert compression_ratio < 1.0, f"No compression achieved: ratio={compression_ratio}"
        assert compression_ratio <= 0.8, (
            f"Compression ratio too high: {compression_ratio} (expected ~0.75)"
        )

    def test_pack_6bit_all_zeros(self):
        """Test pack_6bit() with all zeros."""
        values = [0, 0, 0, 0, 0]
        result = pack_6bit(values)

        # Verify count
        assert result[0] == 5, f"Expected count=5, got {result[0]}"

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == values, f"Unpacking failed: expected {values}, got {unpacked}"

    def test_pack_6bit_all_max_values(self):
        """Test pack_6bit() with all maximum values (39)."""
        values = [39, 39, 39, 39, 39]
        result = pack_6bit(values)

        # Verify count
        assert result[0] == 5, f"Expected count=5, got {result[0]}"

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == values, f"Unpacking failed: expected {values}, got {unpacked}"

    def test_pack_6bit_boundary_values(self):
        """Test pack_6bit() with boundary values (0 and 39)."""
        values = [0, 39, 0, 39, 0, 39]
        result = pack_6bit(values)

        # Verify unpacking
        unpacked = unpack_6bit(result)
        assert unpacked == values, f"Unpacking failed: expected {values}, got {unpacked}"


class TestUnpackingAlgorithm:
    """Test unpacking algorithm (subtask 11.2)."""

    def test_unpack_6bit_with_known_packed_data(self):
        """Test unpack_6bit() with known packed data."""
        # Test case from design document: [25, 27, 18]
        # Packed: [3, 0x65, 0xB4, 0x80]
        packed = bytes([3, 0x65, 0xB4, 0x80])
        result = unpack_6bit(packed)
        expected = [25, 27, 18]
        assert result == expected, f"Expected {expected}, got {result}"

    def test_unpack_6bit_empty_data(self):
        """Test unpack_6bit() with empty data."""
        packed = bytes([0])  # Count = 0
        result = unpack_6bit(packed)
        assert result == [], f"Expected empty list, got {result}"

    def test_unpack_6bit_completely_empty(self):
        """Test unpack_6bit() with completely empty bytes."""
        packed = b""
        result = unpack_6bit(packed)
        assert result == [], f"Expected empty list, got {result}"

    def test_unpack_6bit_single_value(self):
        """Test unpack_6bit() with single value."""
        # Pack a single value first
        values = [25]
        packed = pack_6bit(values)

        # Unpack it
        result = unpack_6bit(packed)
        assert result == values, f"Expected {values}, got {result}"

    def test_round_trip_property_basic(self):
        """Test round-trip property: values → pack → unpack → values."""
        test_cases = [
            [],
            [0],
            [39],
            [10, 20, 30],
            [25, 27, 18],
            [17, 14, 21, 21, 24],  # HELLO
            list(range(40)),  # All valid values
            [0, 0, 0, 0, 0],  # All zeros
            [39, 39, 39, 39, 39],  # All max values
        ]

        for values in test_cases:
            packed = pack_6bit(values)
            unpacked = unpack_6bit(packed)
            assert unpacked == values, f"Round-trip failed for {values}: got {unpacked}"

    def test_round_trip_property_large_input(self):
        """Test round-trip property with large input (255 values)."""
        values = [i % 40 for i in range(255)]
        packed = pack_6bit(values)
        unpacked = unpack_6bit(packed)
        assert unpacked == values, "Round-trip failed for 255 values"

    def test_round_trip_property_random_patterns(self):
        """Test round-trip property with various patterns."""
        test_cases = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],  # Sequential
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],  # Reverse
            [10, 10, 10, 10, 10],  # Repeated
            [0, 39, 0, 39, 0, 39],  # Alternating boundaries
            [5, 15, 25, 35],  # Spaced values
        ]

        for values in test_cases:
            packed = pack_6bit(values)
            unpacked = unpack_6bit(packed)
            assert unpacked == values, f"Round-trip failed for {values}: got {unpacked}"

    def test_count_based_termination(self):
        """Test that unpacking terminates based on count, not data length."""
        # Create packed data with extra bytes that should be ignored
        values = [10, 20, 30]
        packed = pack_6bit(values)

        # Add extra bytes that should be ignored
        packed_with_extra = packed + bytes([0xFF, 0xFF, 0xFF])

        # Unpacking should still return only the original values
        result = unpack_6bit(packed_with_extra)
        assert result == values, f"Count-based termination failed: expected {values}, got {result}"

    def test_count_based_termination_prevents_overread(self):
        """Test that unpacking doesn't read beyond count."""
        # Pack 5 values
        values = [10, 20, 30, 5, 15]
        packed = pack_6bit(values)

        # Unpack should return exactly 5 values
        result = unpack_6bit(packed)
        assert len(result) == 5, f"Expected 5 values, got {len(result)}"
        assert result == values, f"Expected {values}, got {result}"

    def test_unpack_handles_padding_bits(self):
        """Test that unpacking correctly handles padding bits in final byte."""
        # Values that don't align to byte boundary
        test_cases = [
            [10],  # 6 bits, 2 bits padding
            [10, 20],  # 12 bits, 4 bits padding
            [10, 20, 30],  # 18 bits, 6 bits padding
            [10, 20, 30, 5],  # 24 bits, 0 bits padding
        ]

        for values in test_cases:
            packed = pack_6bit(values)
            unpacked = unpack_6bit(packed)
            assert unpacked == values, f"Padding handling failed for {values}: got {unpacked}"


class TestConvenienceFunctions:
    """Test convenience functions pack_text() and unpack_text()."""

    def test_pack_text_basic(self):
        """Test pack_text() with basic text."""
        text = "HELLO"
        result = pack_text(text)

        # Should be bytes
        assert isinstance(result, bytes), f"Expected bytes, got {type(result)}"

        # Should have count prefix
        assert result[0] == 5, f"Expected count=5, got {result[0]}"

    def test_unpack_text_basic(self):
        """Test unpack_text() with basic packed data."""
        text = "HELLO"
        packed = pack_text(text)
        result = unpack_text(packed)

        assert result == text, f"Expected '{text}', got '{result}'"

    def test_pack_unpack_text_round_trip(self):
        """Test round-trip: text → pack_text → unpack_text → text."""
        test_cases = [
            "HELLO",
            "WORLD",
            "PRINT[HELLO WORLD]!",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
            "",  # Empty string
        ]

        for text in test_cases:
            packed = pack_text(text)
            unpacked = unpack_text(packed)
            assert unpacked == text, f"Round-trip failed for '{text}': got '{unpacked}'"

    def test_pack_text_specification_example(self):
        """Test pack_text() with specification example."""
        text = "PRINT[HELLO WORLD]!"
        packed = pack_text(text)
        unpacked = unpack_text(packed)

        assert unpacked == text, f"Specification example failed: '{text}' → '{unpacked}'"

    def test_pack_text_raises_on_too_long(self):
        """Test pack_text() raises ValueError for text > 255 characters."""
        text = "A" * 256
        with pytest.raises(ValueError, match="Cannot pack more than 255 values"):
            pack_text(text)

    def test_pack_text_empty_string(self):
        """Test pack_text() with empty string."""
        text = ""
        packed = pack_text(text)
        unpacked = unpack_text(packed)

        assert unpacked == text, f"Empty string round-trip failed: got '{unpacked}'"

    def test_pack_text_unknown_characters(self):
        """Test pack_text() handles unknown characters (maps to space)."""
        text = "Hello"  # lowercase letters are unknown
        packed = pack_text(text)
        unpacked = unpack_text(packed)

        # Unknown chars map to space, so result should be "H    "
        expected = "H    "
        assert unpacked == expected, f"Expected '{expected}', got '{unpacked}'"


class TestPackingLayerIntegration:
    """Test integration between packing layer and other layers."""

    def test_packing_layer_consistency_with_symbol_layer(self):
        """Test that packing layer produces same results as symbol layer."""
        from src.encoding.sym_6b import decode_symbols, encode_symbols

        text = "PRINT[HELLO WORLD]!"

        # Encode using symbol layer
        integers = encode_symbols(text)

        # Pack using packing layer
        packed = pack_6bit(integers)
        unpacked = unpack_6bit(packed)

        # Should get same integers back
        assert unpacked == integers, (
            f"Packing layer integers {unpacked} don't match symbol layer {integers}"
        )

        # Decode back to text
        recovered_text = decode_symbols(unpacked)
        assert recovered_text == text, f"Text recovery failed: '{text}' → '{recovered_text}'"

    def test_complete_pipeline_text_to_packed_to_text(self):
        """Test complete pipeline: text → integers → packed → integers → text."""
        from src.encoding.sym_6b import decode_symbols, encode_symbols

        test_cases = [
            "HELLO",
            "PRINT[HELLO WORLD]!",
            "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !",
        ]

        for text in test_cases:
            # Forward: text → integers → packed
            integers = encode_symbols(text)
            packed = pack_6bit(integers)

            # Backward: packed → integers → text
            unpacked_integers = unpack_6bit(packed)
            recovered_text = decode_symbols(unpacked_integers)

            assert recovered_text == text, (
                f"Complete pipeline failed for '{text}': got '{recovered_text}'"
            )

    def test_pack_text_unpack_text_matches_manual_pipeline(self):
        """Test that pack_text/unpack_text match manual pipeline."""
        from src.encoding.sym_6b import decode_symbols, encode_symbols

        text = "HELLO WORLD"

        # Using convenience functions
        packed_convenience = pack_text(text)
        unpacked_convenience = unpack_text(packed_convenience)

        # Using manual pipeline
        integers = encode_symbols(text)
        packed_manual = pack_6bit(integers)
        unpacked_integers = unpack_6bit(packed_manual)
        unpacked_manual = decode_symbols(unpacked_integers)

        # Both should produce identical results
        assert packed_convenience == packed_manual, (
            f"Packed data differs: convenience={packed_convenience.hex()}, "
            f"manual={packed_manual.hex()}"
        )
        assert unpacked_convenience == unpacked_manual, (
            f"Unpacked text differs: convenience='{unpacked_convenience}', "
            f"manual='{unpacked_manual}'"
        )
        assert unpacked_convenience == text, (
            f"Round-trip failed: '{text}' → '{unpacked_convenience}'"
        )
