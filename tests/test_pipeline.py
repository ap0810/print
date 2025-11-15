"""Tests for complete pipeline integration (test_pipeline.py).

This module tests the end-to-end encoding and decoding pipeline,
verifying that all layers work together correctly and that the
round-trip guarantee holds across the complete system. Tests include:
- Complete pipeline: text → symbols → hex → integers → packed
- Layer-by-layer transformation verification
- Complete pipeline: packed → integers → hex → symbols → text
- Round-trip guarantee across all layers
- Specification example validation
"""

import pytest

from src.encoding import (
    decode_from_hex,
    decode_pipeline,
    decode_symbols,
    encode_pipeline,
    encode_symbols,
    encode_to_hex,
    pack_6bit,
    pack_text,
    unpack_6bit,
    unpack_text,
)


class TestEndToEndEncoding:
    """Test end-to-end encoding pipeline (subtask 13.1)."""

    def test_complete_pipeline_text_to_symbols(self):
        """Test complete pipeline: text → symbols."""
        text = "HELLO"
        result = encode_pipeline(text, target_layer="symbols")
        expected = [17, 14, 21, 21, 24]  # H=17, E=14, L=21, L=21, O=24
        assert result == expected, f"Expected {expected}, got {result}"

    def test_complete_pipeline_text_to_hex(self):
        """Test complete pipeline: text → hex."""
        text = "HELLO"
        result = encode_pipeline(text, target_layer="hex")
        expected = "x11 x0e x15 x15 x18"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_complete_pipeline_text_to_integers(self):
        """Test complete pipeline: text → integers (alias for symbols)."""
        text = "HELLO"
        result = encode_pipeline(text, target_layer="integers")
        expected = [17, 14, 21, 21, 24]
        assert result == expected, f"Expected {expected}, got {result}"

    def test_complete_pipeline_text_to_packed(self):
        """Test complete pipeline: text → packed bytes."""
        text = "HELLO"
        result = encode_pipeline(text, target_layer="packed")

        # Should be bytes
        assert isinstance(result, bytes), f"Expected bytes, got {type(result)}"

        # First byte should be count (5 for "HELLO")
        assert result[0] == 5, f"Expected count=5, got {result[0]}"

        # Should be able to unpack back to original text
        unpacked = unpack_text(result)
        assert unpacked == text, f"Expected '{text}', got '{unpacked}'"

    def test_layer_by_layer_transformation_basic(self):
        """Test layer-by-layer transformation: text → symbols → hex → packed."""
        text = "HELLO"

        # Layer A: text → symbols
        symbols = encode_symbols(text)
        assert symbols == [17, 14, 21, 21, 24]

        # Layer B: text → hex (independent path)
        hex_codes = encode_to_hex(text)
        assert hex_codes == "x11 x0e x15 x15 x18"

        # Layer D: symbols → packed
        packed = pack_6bit(symbols)
        assert isinstance(packed, bytes)
        assert packed[0] == 5  # count

        # Verify pipeline function produces same results
        pipeline_symbols = encode_pipeline(text, target_layer="symbols")
        pipeline_hex = encode_pipeline(text, target_layer="hex")
        encode_pipeline(text, target_layer="packed")

        assert pipeline_symbols == symbols
        assert pipeline_hex == hex_codes
        # Note: pipeline_packed uses pack_text which is equivalent to encode_symbols + pack_6bit

    def test_layer_by_layer_transformation_specification_example(self):
        """Test layer-by-layer transformation with specification example."""
        text = "PRINT[HELLO WORLD]!"

        # Layer A: text → symbols
        symbols = encode_symbols(text)
        expected_symbols = [
            25,
            27,
            18,
            23,
            29,
            36,
            17,
            14,
            21,
            21,
            24,
            38,
            32,
            24,
            27,
            21,
            13,
            37,
            39,
        ]
        assert symbols == expected_symbols

        # Layer B: text → hex
        hex_codes = encode_to_hex(text)
        expected_hex = "x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27"
        assert hex_codes == expected_hex

        # Layer D: symbols → packed
        packed = pack_6bit(symbols)
        assert isinstance(packed, bytes)
        assert packed[0] == len(symbols)  # count should match symbol count

        # Verify all layers produce consistent results
        assert encode_pipeline(text, target_layer="symbols") == symbols
        assert encode_pipeline(text, target_layer="hex") == hex_codes

    def test_complete_pipeline_all_40_characters(self):
        """Test complete pipeline with all 40 supported characters."""
        text = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"

        # Encode through all layers
        symbols = encode_pipeline(text, target_layer="symbols")
        hex_codes = encode_pipeline(text, target_layer="hex")
        packed = encode_pipeline(text, target_layer="packed")

        # Verify symbol count matches text length
        assert len(symbols) == len(text)

        # Verify all symbols are in valid range [0, 39]
        assert all(0 <= s <= 39 for s in symbols)

        # Verify hex codes are properly formatted
        hex_list = hex_codes.split()
        assert len(hex_list) == len(text)
        assert all(code.startswith("x") for code in hex_list)

        # Verify packed format
        assert isinstance(packed, bytes)
        assert packed[0] == len(text)  # count byte

    def test_complete_pipeline_empty_string(self):
        """Test complete pipeline with empty string."""
        text = ""

        # All layers should handle empty input
        symbols = encode_pipeline(text, target_layer="symbols")
        assert symbols == []

        hex_codes = encode_pipeline(text, target_layer="hex")
        assert hex_codes == ""

        packed = encode_pipeline(text, target_layer="packed")
        assert isinstance(packed, bytes)
        assert len(packed) == 1  # Just count byte
        assert packed[0] == 0  # count = 0

    def test_complete_pipeline_single_character(self):
        """Test complete pipeline with single character."""
        test_cases = [
            ("A", [10], "x0a"),
            ("1", [1], "x01"),
            (" ", [38], "x26"),
            ("!", [39], "x27"),
        ]

        for text, expected_symbols, expected_hex in test_cases:
            symbols = encode_pipeline(text, target_layer="symbols")
            assert symbols == expected_symbols

            hex_codes = encode_pipeline(text, target_layer="hex")
            assert hex_codes == expected_hex

            packed = encode_pipeline(text, target_layer="packed")
            assert packed[0] == 1  # count = 1

    def test_complete_pipeline_digits(self):
        """Test complete pipeline with digits."""
        text = "1234567890"

        symbols = encode_pipeline(text, target_layer="symbols")
        expected = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]
        assert symbols == expected

        hex_codes = encode_pipeline(text, target_layer="hex")
        expected_hex = "x01 x02 x03 x04 x05 x06 x07 x08 x09 x00"
        assert hex_codes == expected_hex

    def test_complete_pipeline_special_characters(self):
        """Test complete pipeline with special characters."""
        text = "[] !"

        symbols = encode_pipeline(text, target_layer="symbols")
        expected = [36, 37, 38, 39]  # [=36, ]=37, space=38, !=39
        assert symbols == expected

        hex_codes = encode_pipeline(text, target_layer="hex")
        expected_hex = "x24 x25 x26 x27"
        assert hex_codes == expected_hex

    def test_complete_pipeline_long_text(self):
        """Test complete pipeline with longer text (within 255 limit)."""
        text = "HELLO WORLD " * 10  # ~120 characters
        assert len(text) <= 255

        # All layers should handle this
        symbols = encode_pipeline(text, target_layer="symbols")
        assert len(symbols) == len(text)

        hex_codes = encode_pipeline(text, target_layer="hex")
        assert len(hex_codes.split()) == len(text)

        packed = encode_pipeline(text, target_layer="packed")
        assert packed[0] == len(text)

    def test_complete_pipeline_max_length(self):
        """Test complete pipeline with maximum length (255 characters)."""
        text = "A" * 255

        symbols = encode_pipeline(text, target_layer="symbols")
        assert len(symbols) == 255

        hex_codes = encode_pipeline(text, target_layer="hex")
        assert len(hex_codes.split()) == 255

        packed = encode_pipeline(text, target_layer="packed")
        assert packed[0] == 255

    def test_complete_pipeline_exceeds_packing_limit(self):
        """Test that pipeline raises error when text exceeds 255 character limit."""
        text = "A" * 256

        # Symbol and hex layers should work
        symbols = encode_pipeline(text, target_layer="symbols")
        assert len(symbols) == 256

        hex_codes = encode_pipeline(text, target_layer="hex")
        assert len(hex_codes.split()) == 256

        # Packed layer should raise ValueError
        with pytest.raises(ValueError, match="Cannot pack more than 255 values"):
            encode_pipeline(text, target_layer="packed")

    def test_encode_pipeline_invalid_target_layer(self):
        """Test that encode_pipeline raises ValueError for invalid target layer."""
        text = "HELLO"

        invalid_layers = ["invalid", "bytes", "binary", "text", ""]

        for layer in invalid_layers:
            with pytest.raises(ValueError, match="Invalid target_layer"):
                encode_pipeline(text, target_layer=layer)


class TestEndToEndDecoding:
    """Test end-to-end decoding pipeline (subtask 13.2)."""

    def test_complete_pipeline_symbols_to_text(self):
        """Test complete pipeline: symbols → text."""
        symbols = [17, 14, 21, 21, 24]  # HELLO
        result = decode_pipeline(symbols, source_layer="symbols")
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_complete_pipeline_integers_to_text(self):
        """Test complete pipeline: integers → text (alias for symbols)."""
        integers = [17, 14, 21, 21, 24]  # HELLO
        result = decode_pipeline(integers, source_layer="integers")
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_complete_pipeline_hex_to_text(self):
        """Test complete pipeline: hex → text."""
        hex_codes = "x11 x0e x15 x15 x18"  # HELLO
        result = decode_pipeline(hex_codes, source_layer="hex")
        expected = "HELLO"
        assert result == expected, f"Expected '{expected}', got '{result}'"

    def test_complete_pipeline_packed_to_text(self):
        """Test complete pipeline: packed → text."""
        text = "HELLO"
        packed = pack_text(text)

        result = decode_pipeline(packed, source_layer="packed")
        assert result == text, f"Expected '{text}', got '{result}'"

    def test_layer_by_layer_reverse_transformation(self):
        """Test layer-by-layer reverse transformation: packed → integers → text."""
        original_text = "HELLO"

        # Forward: text → packed
        packed = pack_text(original_text)

        # Reverse Layer D: packed → integers
        integers = unpack_6bit(packed)
        assert integers == [17, 14, 21, 21, 24]

        # Reverse Layer A: integers → text
        text = decode_symbols(integers)
        assert text == original_text

        # Verify pipeline function produces same results
        pipeline_text = decode_pipeline(packed, source_layer="packed")
        assert pipeline_text == original_text

    def test_layer_by_layer_reverse_transformation_specification_example(self):
        """Test layer-by-layer reverse transformation with specification example."""
        original_text = "PRINT[HELLO WORLD]!"

        # Forward: text → packed
        packed = pack_text(original_text)

        # Reverse Layer D: packed → integers
        integers = unpack_6bit(packed)
        expected_integers = [
            25,
            27,
            18,
            23,
            29,
            36,
            17,
            14,
            21,
            21,
            24,
            38,
            32,
            24,
            27,
            21,
            13,
            37,
            39,
        ]
        assert integers == expected_integers

        # Reverse Layer A: integers → text
        text = decode_symbols(integers)
        assert text == original_text

        # Verify pipeline function
        pipeline_text = decode_pipeline(packed, source_layer="packed")
        assert pipeline_text == original_text

    def test_complete_pipeline_all_layers_reverse(self):
        """Test complete reverse pipeline through all layers."""
        original_text = "PRINT[HELLO WORLD]!"

        # Test decoding from each layer
        symbols = encode_symbols(original_text)
        hex_codes = encode_to_hex(original_text)
        packed = pack_text(original_text)

        # Decode from symbols
        text_from_symbols = decode_pipeline(symbols, source_layer="symbols")
        assert text_from_symbols == original_text

        # Decode from hex
        text_from_hex = decode_pipeline(hex_codes, source_layer="hex")
        assert text_from_hex == original_text

        # Decode from packed
        text_from_packed = decode_pipeline(packed, source_layer="packed")
        assert text_from_packed == original_text

    def test_round_trip_guarantee_symbols(self):
        """Test round-trip guarantee: text → symbols → text."""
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
            encoded = encode_pipeline(text, target_layer="symbols")
            decoded = decode_pipeline(encoded, source_layer="symbols")
            assert decoded == text, f"Round-trip failed for '{text}': got '{decoded}'"

    def test_round_trip_guarantee_hex(self):
        """Test round-trip guarantee: text → hex → text."""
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
            encoded = encode_pipeline(text, target_layer="hex")
            decoded = decode_pipeline(encoded, source_layer="hex")
            assert decoded == text, f"Round-trip failed for '{text}': got '{decoded}'"

    def test_round_trip_guarantee_packed(self):
        """Test round-trip guarantee: text → packed → text."""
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
            encoded = encode_pipeline(text, target_layer="packed")
            decoded = decode_pipeline(encoded, source_layer="packed")
            assert decoded == text, f"Round-trip failed for '{text}': got '{decoded}'"

    def test_round_trip_guarantee_all_40_characters(self):
        """Test round-trip guarantee with all 40 characters."""
        text = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"

        # Test through all layers
        for layer in ["symbols", "hex", "packed"]:
            encoded = encode_pipeline(text, target_layer=layer)
            decoded = decode_pipeline(encoded, source_layer=layer)
            assert decoded == text, f"Round-trip failed for layer '{layer}': '{text}' → '{decoded}'"

    def test_round_trip_guarantee_long_text(self):
        """Test round-trip guarantee with longer text."""
        text = "HELLO WORLD " * 20  # ~240 characters
        assert len(text) <= 255

        for layer in ["symbols", "hex", "packed"]:
            encoded = encode_pipeline(text, target_layer=layer)
            decoded = decode_pipeline(encoded, source_layer=layer)
            assert decoded == text, f"Round-trip failed for layer '{layer}' with long text"

    def test_round_trip_guarantee_max_length(self):
        """Test round-trip guarantee with maximum length (255 characters)."""
        text = "A" * 255

        for layer in ["symbols", "hex", "packed"]:
            encoded = encode_pipeline(text, target_layer=layer)
            decoded = decode_pipeline(encoded, source_layer=layer)
            assert decoded == text, f"Round-trip failed for layer '{layer}' with max length"

    def test_decode_pipeline_invalid_source_layer(self):
        """Test that decode_pipeline raises ValueError for invalid source layer."""
        data = [17, 14, 21, 21, 24]

        invalid_layers = ["invalid", "bytes", "binary", "text", ""]

        for layer in invalid_layers:
            with pytest.raises(ValueError, match="Invalid source_layer"):
                decode_pipeline(data, source_layer=layer)

    def test_decode_pipeline_type_mismatch_symbols(self):
        """Test that decode_pipeline raises TypeError for wrong data type (symbols)."""
        # Symbols layer expects list, not string
        with pytest.raises(TypeError, match="Expected list"):
            decode_pipeline("not a list", source_layer="symbols")

    def test_decode_pipeline_type_mismatch_hex(self):
        """Test that decode_pipeline raises TypeError for wrong data type (hex)."""
        # Hex layer expects string, not list
        with pytest.raises(TypeError, match="Expected str"):
            decode_pipeline([1, 2, 3], source_layer="hex")

    def test_decode_pipeline_type_mismatch_packed(self):
        """Test that decode_pipeline raises TypeError for wrong data type (packed)."""
        # Packed layer expects bytes, not string
        with pytest.raises(TypeError, match="Expected bytes"):
            decode_pipeline("not bytes", source_layer="packed")


class TestSpecificationExample:
    """Test specification example validation (subtask 13.3)."""

    def test_specification_example_encodes_correctly(self):
        """Test that 'PRINT[HELLO WORLD]!' encodes correctly."""
        text = "PRINT[HELLO WORLD]!"

        # Test symbol encoding
        symbols = encode_pipeline(text, target_layer="symbols")
        expected_symbols = [
            25,
            27,
            18,
            23,
            29,
            36,
            17,
            14,
            21,
            21,
            24,
            38,
            32,
            24,
            27,
            21,
            13,
            37,
            39,
        ]
        assert symbols == expected_symbols, (
            f"Symbol encoding failed: expected {expected_symbols}, got {symbols}"
        )

        # Test hex encoding
        hex_codes = encode_pipeline(text, target_layer="hex")
        expected_hex = "x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27"
        assert hex_codes == expected_hex, (
            f"Hex encoding failed: expected '{expected_hex}', got '{hex_codes}'"
        )

        # Test packed encoding
        packed = encode_pipeline(text, target_layer="packed")
        assert isinstance(packed, bytes)
        assert packed[0] == len(text)  # count byte

    def test_specification_example_decodes_correctly(self):
        """Test that 'PRINT[HELLO WORLD]!' decodes correctly."""
        text = "PRINT[HELLO WORLD]!"

        # Encode through all layers
        symbols = encode_pipeline(text, target_layer="symbols")
        hex_codes = encode_pipeline(text, target_layer="hex")
        packed = encode_pipeline(text, target_layer="packed")

        # Decode from each layer
        text_from_symbols = decode_pipeline(symbols, source_layer="symbols")
        assert text_from_symbols == text

        text_from_hex = decode_pipeline(hex_codes, source_layer="hex")
        assert text_from_hex == text

        text_from_packed = decode_pipeline(packed, source_layer="packed")
        assert text_from_packed == text

    def test_specification_example_round_trip(self):
        """Test complete round-trip for specification example."""
        text = "PRINT[HELLO WORLD]!"

        # Test round-trip through all layers
        for layer in ["symbols", "hex", "packed"]:
            encoded = encode_pipeline(text, target_layer=layer)
            decoded = decode_pipeline(encoded, source_layer=layer)
            assert decoded == text, (
                f"Round-trip failed for specification example through '{layer}' layer"
            )

    def test_specification_example_hex_codes_match_documentation(self):
        """Test that hex codes match documented values."""
        text = "PRINT[HELLO WORLD]!"
        hex_codes = encode_pipeline(text, target_layer="hex")

        # Expected hex codes from specification
        # P=25=0x19, R=27=0x1b, I=18=0x12, N=23=0x17, T=29=0x1d
        # [=36=0x24, H=17=0x11, E=14=0x0e, L=21=0x15, L=21=0x15, O=24=0x18
        # space=38=0x26, W=32=0x20, O=24=0x18, R=27=0x1b, L=21=0x15, D=13=0x0d
        # ]=37=0x25, !=39=0x27
        expected_hex = "x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27"

        assert hex_codes == expected_hex, (
            f"Hex codes don't match documentation:\nExpected: {expected_hex}\nGot:      {hex_codes}"
        )

    def test_specification_example_character_mappings(self):
        """Test individual character mappings from specification example."""
        # Test specific character mappings mentioned in specification
        char_mappings = {
            "P": 25,
            "R": 27,
            "I": 18,
            "N": 23,
            "T": 29,
            "[": 36,
            "H": 17,
            "E": 14,
            "L": 21,
            "O": 24,
            " ": 38,
            "W": 32,
            "D": 13,
            "]": 37,
            "!": 39,
        }

        for char, expected_value in char_mappings.items():
            symbols = encode_pipeline(char, target_layer="symbols")
            assert symbols == [expected_value], (
                f"Character '{char}' should map to {expected_value}, got {symbols[0]}"
            )

    def test_specification_example_compression_ratio(self):
        """Test compression ratio for specification example."""
        text = "PRINT[HELLO WORLD]!"

        # Original size: 19 bytes (1 byte per character)
        original_size = len(text)

        # Packed size
        packed = encode_pipeline(text, target_layer="packed")
        packed_size = len(packed)

        # Compression ratio should be approximately 0.75 (6 bits / 8 bits)
        # With count byte overhead: (1 + ceil(19 * 6 / 8)) / 19 = 15 / 19 ≈ 0.79
        compression_ratio = packed_size / original_size

        # Should achieve some compression
        assert compression_ratio < 1.0, f"No compression achieved: ratio={compression_ratio}"

        # Should be close to theoretical 0.75 (allow overhead for count byte)
        assert 0.7 < compression_ratio < 0.85, (
            f"Compression ratio {compression_ratio} outside expected range [0.7, 0.85]"
        )


class TestPipelineConsistency:
    """Test consistency across pipeline layers."""

    def test_pipeline_consistency_symbols_vs_manual(self):
        """Test that pipeline produces same results as manual layer calls."""
        text = "HELLO WORLD"

        # Using pipeline
        pipeline_result = encode_pipeline(text, target_layer="symbols")

        # Using manual layer call
        manual_result = encode_symbols(text)

        assert pipeline_result == manual_result, (
            f"Pipeline result {pipeline_result} doesn't match manual {manual_result}"
        )

    def test_pipeline_consistency_hex_vs_manual(self):
        """Test that pipeline hex encoding matches manual hex encoding."""
        text = "HELLO WORLD"

        # Using pipeline
        pipeline_result = encode_pipeline(text, target_layer="hex")

        # Using manual layer call
        manual_result = encode_to_hex(text)

        assert pipeline_result == manual_result, (
            f"Pipeline result '{pipeline_result}' doesn't match manual '{manual_result}'"
        )

    def test_pipeline_consistency_packed_vs_manual(self):
        """Test that pipeline packed encoding matches manual packed encoding."""
        text = "HELLO WORLD"

        # Using pipeline
        pipeline_result = encode_pipeline(text, target_layer="packed")

        # Using manual layer call
        manual_result = pack_text(text)

        assert pipeline_result == manual_result, (
            f"Pipeline result {pipeline_result.hex()} doesn't match manual {manual_result.hex()}"
        )

    def test_pipeline_consistency_decode_symbols_vs_manual(self):
        """Test that pipeline decode matches manual decode for symbols."""
        symbols = [17, 14, 21, 21, 24]

        # Using pipeline
        pipeline_result = decode_pipeline(symbols, source_layer="symbols")

        # Using manual layer call
        manual_result = decode_symbols(symbols)

        assert pipeline_result == manual_result, (
            f"Pipeline result '{pipeline_result}' doesn't match manual '{manual_result}'"
        )

    def test_pipeline_consistency_decode_hex_vs_manual(self):
        """Test that pipeline decode matches manual decode for hex."""
        hex_codes = "x11 x0e x15 x15 x18"

        # Using pipeline
        pipeline_result = decode_pipeline(hex_codes, source_layer="hex")

        # Using manual layer call
        manual_result = decode_from_hex(hex_codes)

        assert pipeline_result == manual_result, (
            f"Pipeline result '{pipeline_result}' doesn't match manual '{manual_result}'"
        )

    def test_pipeline_consistency_decode_packed_vs_manual(self):
        """Test that pipeline decode matches manual decode for packed."""
        text = "HELLO"
        packed = pack_text(text)

        # Using pipeline
        pipeline_result = decode_pipeline(packed, source_layer="packed")

        # Using manual layer call
        manual_result = unpack_text(packed)

        assert pipeline_result == manual_result, (
            f"Pipeline result '{pipeline_result}' doesn't match manual '{manual_result}'"
        )

    def test_pipeline_layer_equivalence_symbols_integers(self):
        """Test that 'symbols' and 'integers' layers are equivalent."""
        text = "HELLO WORLD"

        symbols_result = encode_pipeline(text, target_layer="symbols")
        integers_result = encode_pipeline(text, target_layer="integers")

        assert symbols_result == integers_result, (
            "Symbols and integers layers should be equivalent"
        )

        # Test decode as well
        decoded_symbols = decode_pipeline(symbols_result, source_layer="symbols")
        decoded_integers = decode_pipeline(integers_result, source_layer="integers")

        assert decoded_symbols == decoded_integers == text

    def test_pipeline_all_layers_produce_consistent_results(self):
        """Test that all layers maintain consistency when chained."""
        text = "PRINT[HELLO WORLD]!"

        # Encode through each layer
        symbols = encode_pipeline(text, target_layer="symbols")
        hex_codes = encode_pipeline(text, target_layer="hex")
        packed = encode_pipeline(text, target_layer="packed")

        # Decode from each layer
        text_from_symbols = decode_pipeline(symbols, source_layer="symbols")
        text_from_hex = decode_pipeline(hex_codes, source_layer="hex")
        text_from_packed = decode_pipeline(packed, source_layer="packed")

        # All should produce original text
        assert text_from_symbols == text
        assert text_from_hex == text
        assert text_from_packed == text

        # All decoded results should be identical
        assert text_from_symbols == text_from_hex == text_from_packed

    def test_pipeline_intermediate_layer_consistency(self):
        """Test that intermediate representations are consistent across layers."""
        text = "HELLO"

        # Get symbols from pipeline
        symbols = encode_pipeline(text, target_layer="symbols")

        # Get hex codes and extract integers
        hex_codes = encode_pipeline(text, target_layer="hex")
        hex_list = hex_codes.split()

        # Convert hex codes to integers manually
        from src.encoding.hex_6b import hex_to_int

        hex_integers = [hex_to_int(code) for code in hex_list]

        # Symbols and hex-derived integers should match
        assert symbols == hex_integers, (
            f"Symbols {symbols} don't match hex-derived integers {hex_integers}"
        )

    def test_pipeline_preserves_data_integrity(self):
        """Test that pipeline preserves data integrity through all transformations."""
        test_cases = [
            "HELLO",
            "PRINT[HELLO WORLD]!",
            "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !",
            "",
            "A",
        ]

        for text in test_cases:
            # Encode and decode through all layers
            for layer in ["symbols", "hex", "packed"]:
                encoded = encode_pipeline(text, target_layer=layer)
                decoded = decode_pipeline(encoded, source_layer=layer)

                # Data integrity check: decoded should exactly match original
                assert decoded == text, (
                    f"Data integrity violated for '{text}' through '{layer}' layer: got '{decoded}'"
                )

                # Length preservation check (for non-packed layers)
                if layer in ["symbols", "hex"]:
                    if layer == "symbols":
                        assert len(encoded) == len(text)
                    elif layer == "hex":
                        assert len(encoded.split()) == len(text)
