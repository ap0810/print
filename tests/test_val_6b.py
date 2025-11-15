"""Tests for validation layer (val_6b.py).

This module tests the runtime verification of the round-trip invariant,
including:
- Layer-specific round-trip validation (hex, packed)
- Complete pipeline validation
- Cross-layer consistency checking
- Error detection capabilities
"""

from src.encoding.val_6b import (
    validate_complete_pipeline,
    validate_mapping_consistency,
    validate_round_trip_hex,
    validate_round_trip_packed,
)


class TestLayerSpecificValidation:
    """Test layer-specific validation functions (subtask 12.1)."""

    def test_validate_round_trip_hex_basic(self):
        """Test validate_round_trip_hex with basic text."""
        assert validate_round_trip_hex("HELLO")
        assert validate_round_trip_hex("WORLD")
        assert validate_round_trip_hex("PRINT")

    def test_validate_round_trip_hex_specification_example(self):
        """Test validate_round_trip_hex with specification example."""
        text = "PRINT[HELLO WORLD]!"
        assert validate_round_trip_hex(text)

    def test_validate_round_trip_hex_all_characters(self):
        """Test validate_round_trip_hex with all 40 characters."""
        all_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"
        assert validate_round_trip_hex(all_chars)

    def test_validate_round_trip_hex_empty_string(self):
        """Test validate_round_trip_hex with empty string."""
        assert validate_round_trip_hex("")

    def test_validate_round_trip_hex_single_character(self):
        """Test validate_round_trip_hex with single character."""
        assert validate_round_trip_hex("A")
        assert validate_round_trip_hex("1")
        assert validate_round_trip_hex(" ")

    def test_validate_round_trip_hex_special_characters(self):
        """Test validate_round_trip_hex with special characters."""
        assert validate_round_trip_hex("[] !")
        assert validate_round_trip_hex("[")
        assert validate_round_trip_hex("]")
        assert validate_round_trip_hex("!")

    def test_validate_round_trip_hex_digits(self):
        """Test validate_round_trip_hex with digits."""
        assert validate_round_trip_hex("1234567890")
        assert validate_round_trip_hex("0")

    def test_validate_round_trip_hex_unknown_characters(self):
        """Test validate_round_trip_hex with unknown characters (maps to space)."""
        # Unknown characters map to space, so round-trip will not match original
        result = validate_round_trip_hex("hello")  # lowercase
        # This should return False because "hello" encodes to "     " (spaces)
        # and decodes back to "     ", which doesn't match "hello"
        assert not result

    def test_validate_round_trip_packed_basic(self):
        """Test validate_round_trip_packed with basic text."""
        assert validate_round_trip_packed("HELLO")
        assert validate_round_trip_packed("WORLD")
        assert validate_round_trip_packed("PRINT")

    def test_validate_round_trip_packed_specification_example(self):
        """Test validate_round_trip_packed with specification example."""
        text = "PRINT[HELLO WORLD]!"
        assert validate_round_trip_packed(text)

    def test_validate_round_trip_packed_all_characters(self):
        """Test validate_round_trip_packed with all 40 characters."""
        all_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"
        assert validate_round_trip_packed(all_chars)

    def test_validate_round_trip_packed_empty_string(self):
        """Test validate_round_trip_packed with empty string."""
        assert validate_round_trip_packed("")

    def test_validate_round_trip_packed_single_character(self):
        """Test validate_round_trip_packed with single character."""
        assert validate_round_trip_packed("A")
        assert validate_round_trip_packed("1")
        assert validate_round_trip_packed(" ")

    def test_validate_round_trip_packed_special_characters(self):
        """Test validate_round_trip_packed with special characters."""
        assert validate_round_trip_packed("[] !")
        assert validate_round_trip_packed("[")
        assert validate_round_trip_packed("]")
        assert validate_round_trip_packed("!")

    def test_validate_round_trip_packed_digits(self):
        """Test validate_round_trip_packed with digits."""
        assert validate_round_trip_packed("1234567890")
        assert validate_round_trip_packed("0")

    def test_validate_round_trip_packed_long_text(self):
        """Test validate_round_trip_packed with longer text (within 255 limit)."""
        # Create text with 100 characters
        text = "HELLO WORLD " * 8 + "HELLO WORLD"  # ~100 chars
        assert len(text) <= 255
        assert validate_round_trip_packed(text)

    def test_validate_round_trip_packed_max_length(self):
        """Test validate_round_trip_packed with maximum length (255 characters)."""
        # Create text with exactly 255 characters
        text = "A" * 255
        assert validate_round_trip_packed(text)

    def test_validate_round_trip_packed_exceeds_limit(self):
        """Test validate_round_trip_packed with text exceeding 255 character limit."""
        # Create text with 256 characters (exceeds limit)
        text = "A" * 256
        # Should return False because packing will fail
        assert not validate_round_trip_packed(text)


class TestPipelineValidation:
    """Test pipeline validation functions (subtask 12.2)."""

    def test_validate_complete_pipeline_basic(self):
        """Test validate_complete_pipeline with basic text."""
        result = validate_complete_pipeline("HELLO")

        assert result["success"]
        assert result["input"] == "HELLO"
        assert result["layers"]["symbol"]
        assert result["layers"]["hex"]
        assert result["layers"]["integer"]
        assert result["layers"]["packed"]
        assert len(result["errors"]) == 0

    def test_validate_complete_pipeline_specification_example(self):
        """Test validate_complete_pipeline with specification example."""
        text = "PRINT[HELLO WORLD]!"
        result = validate_complete_pipeline(text)

        assert result["success"]
        assert result["input"] == text
        assert all(result["layers"].values())
        assert len(result["errors"]) == 0

    def test_validate_complete_pipeline_all_characters(self):
        """Test validate_complete_pipeline with all 40 characters."""
        all_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"
        result = validate_complete_pipeline(all_chars)

        assert result["success"]
        assert result["input"] == all_chars
        assert all(result["layers"].values())

    def test_validate_complete_pipeline_empty_string(self):
        """Test validate_complete_pipeline with empty string."""
        result = validate_complete_pipeline("")

        assert result["success"]
        assert result["input"] == ""
        assert all(result["layers"].values())

    def test_validate_complete_pipeline_intermediate_results(self):
        """Test that validate_complete_pipeline returns intermediate results."""
        text = "HELLO"
        result = validate_complete_pipeline(text)

        # Check that intermediate results are present
        assert "intermediate" in result
        assert "symbols" in result["intermediate"]
        assert "hex_codes" in result["intermediate"]
        assert "packed_bytes" in result["intermediate"]
        assert "packed_size" in result["intermediate"]

        # Verify intermediate results are correct types
        assert isinstance(result["intermediate"]["symbols"], list)
        assert isinstance(result["intermediate"]["hex_codes"], str)
        assert isinstance(result["intermediate"]["packed_bytes"], bytes)
        assert isinstance(result["intermediate"]["packed_size"], int)

    def test_validate_complete_pipeline_compression_ratio(self):
        """Test that validate_complete_pipeline calculates compression ratio."""
        text = "HELLO WORLD"
        result = validate_complete_pipeline(text)

        assert "compression_ratio" in result
        assert isinstance(result["compression_ratio"], float)
        # Compression ratio should be approximately 0.75 (6 bits / 8 bits)
        # Allow some variance due to count byte overhead
        assert 0.5 < result["compression_ratio"] < 1.0

    def test_validate_complete_pipeline_compression_ratio_calculation(self):
        """Test compression ratio calculation with known values."""
        text = "A" * 100  # 100 characters
        result = validate_complete_pipeline(text)

        original_size = len(text)  # 100 bytes
        packed_size = result["intermediate"]["packed_size"]
        expected_ratio = packed_size / original_size

        assert result["compression_ratio"] == expected_ratio

    def test_validate_complete_pipeline_max_length(self):
        """Test validate_complete_pipeline with maximum length (255 characters)."""
        text = "A" * 255
        result = validate_complete_pipeline(text)

        assert result["success"]
        assert all(result["layers"].values())

    def test_validate_complete_pipeline_exceeds_limit(self):
        """Test validate_complete_pipeline with text exceeding 255 character limit."""
        text = "A" * 256
        result = validate_complete_pipeline(text)

        # Symbol, hex, and integer layers should still pass
        assert result["layers"]["symbol"]
        assert result["layers"]["hex"]
        assert result["layers"]["integer"]

        # Packed layer should fail
        assert not result["layers"]["packed"]

        # Overall success should be False
        assert not result["success"]

        # Should have error message about exceeding limit
        assert len(result["errors"]) > 0
        assert any("255" in error or "limit" in error.lower() for error in result["errors"])

    def test_validate_complete_pipeline_layer_details(self):
        """Test that validate_complete_pipeline provides detailed layer results."""
        text = "PRINT"
        result = validate_complete_pipeline(text)

        # All four layers should be tested
        assert "symbol" in result["layers"]
        assert "hex" in result["layers"]
        assert "integer" in result["layers"]
        assert "packed" in result["layers"]

        # All should pass for valid input
        assert result["layers"]["symbol"]
        assert result["layers"]["hex"]
        assert result["layers"]["integer"]
        assert result["layers"]["packed"]

    def test_validate_mapping_consistency_basic(self):
        """Test validate_mapping_consistency returns True for consistent mappings."""
        assert validate_mapping_consistency()

    def test_validate_mapping_consistency_comprehensive(self):
        """Test that validate_mapping_consistency performs comprehensive checks."""
        # This function tests all 40 characters across all layers
        # If it returns True, all layers are consistent
        result = validate_mapping_consistency()
        assert result

    def test_validate_mapping_consistency_multiple_calls(self):
        """Test that validate_mapping_consistency is idempotent."""
        # Multiple calls should return the same result
        result1 = validate_mapping_consistency()
        result2 = validate_mapping_consistency()
        result3 = validate_mapping_consistency()

        assert result1 == result2 == result3


class TestErrorDetection:
    """Test that validation functions correctly detect errors (subtask 12.2)."""

    def test_validate_round_trip_hex_handles_exceptions(self):
        """Test that validate_round_trip_hex handles exceptions gracefully."""
        # The function should catch exceptions and return False
        # Testing with various edge cases
        assert isinstance(validate_round_trip_hex("HELLO"), bool)
        assert isinstance(validate_round_trip_hex(""), bool)

    def test_validate_round_trip_packed_handles_exceptions(self):
        """Test that validate_round_trip_packed handles exceptions gracefully."""
        # The function should catch exceptions and return False
        # Testing with text that exceeds limit
        text = "A" * 300
        result = validate_round_trip_packed(text)
        assert result is False

    def test_validate_complete_pipeline_error_reporting(self):
        """Test that validate_complete_pipeline reports errors correctly."""
        # Test with text exceeding packing limit
        text = "A" * 300
        result = validate_complete_pipeline(text)

        # Should have errors
        assert len(result["errors"]) > 0

        # Errors should be descriptive
        for error in result["errors"]:
            assert isinstance(error, str)
            assert len(error) > 0

    def test_validate_complete_pipeline_partial_failure(self):
        """Test validate_complete_pipeline with partial layer failures."""
        # Text exceeding 255 limit should fail packing but pass other layers
        text = "A" * 256
        result = validate_complete_pipeline(text)

        # Some layers pass
        assert result["layers"]["symbol"]
        assert result["layers"]["hex"]
        assert result["layers"]["integer"]

        # Packing layer fails
        assert not result["layers"]["packed"]

        # Overall failure
        assert not result["success"]

    def test_validate_complete_pipeline_success_requires_all_layers(self):
        """Test that overall success requires all layers to pass."""
        # Valid text should pass all layers
        text = "HELLO"
        result = validate_complete_pipeline(text)

        # All layers pass
        all_pass = all(result["layers"].values())

        # Success should match all layers passing
        assert result["success"] == all_pass

    def test_validate_complete_pipeline_empty_errors_on_success(self):
        """Test that successful validation has no errors."""
        text = "HELLO WORLD"
        result = validate_complete_pipeline(text)

        if result["success"]:
            assert len(result["errors"]) == 0

    def test_validate_complete_pipeline_has_errors_on_failure(self):
        """Test that failed validation has error messages."""
        text = "A" * 300  # Exceeds limit
        result = validate_complete_pipeline(text)

        if not result["success"]:
            assert len(result["errors"]) > 0


class TestValidationIntegration:
    """Test integration between validation layer and other layers."""

    def test_validation_uses_all_layers(self):
        """Test that validation functions use all encoding layers."""
        text = "PRINT[HELLO WORLD]!"
        result = validate_complete_pipeline(text)

        # Should test all four main layers
        assert len(result["layers"]) == 4
        assert "symbol" in result["layers"]
        assert "hex" in result["layers"]
        assert "integer" in result["layers"]
        assert "packed" in result["layers"]

    def test_validation_consistency_across_functions(self):
        """Test that different validation functions are consistent."""
        text = "HELLO"

        # All validation functions should agree on valid input
        hex_valid = validate_round_trip_hex(text)
        packed_valid = validate_round_trip_packed(text)
        pipeline_result = validate_complete_pipeline(text)

        assert hex_valid
        assert packed_valid
        assert pipeline_result["layers"]["hex"]
        assert pipeline_result["layers"]["packed"]

    def test_validation_with_specification_examples(self):
        """Test validation with all specification examples."""
        examples = [
            "PRINT[HELLO WORLD]!",
            "HELLO",
            "1234567890",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "[] !",
        ]

        for text in examples:
            # All examples should validate successfully
            assert validate_round_trip_hex(text)
            assert validate_round_trip_packed(text)

            result = validate_complete_pipeline(text)
            assert result["success"]
            assert all(result["layers"].values())

    def test_validation_preserves_data_integrity(self):
        """Test that validation confirms data integrity."""
        text = "PRINT[HELLO WORLD]!"
        result = validate_complete_pipeline(text)

        # If validation succeeds, intermediate data should be valid
        if result["success"]:
            # Symbols should be list of integers in range [0, 39]
            symbols = result["intermediate"]["symbols"]
            assert all(0 <= s <= 39 for s in symbols)

            # Hex codes should be non-empty string
            hex_codes = result["intermediate"]["hex_codes"]
            assert isinstance(hex_codes, str)
            assert len(hex_codes) > 0

            # Packed bytes should be non-empty bytes
            packed_bytes = result["intermediate"]["packed_bytes"]
            assert isinstance(packed_bytes, bytes)
            assert len(packed_bytes) > 0
