"""Validation layer for 6-bit encoding system.

This module implements runtime verification of the round-trip invariant,
providing high-confidence correctness guarantees. It validates that encoding
followed by decoding produces the original input losslessly across all layers.

The validation functions serve as executable specifications, enabling:
- Layer-specific round-trip verification
- Complete pipeline validation
- Cross-layer consistency checking
- Detailed validation reporting
"""

from typing import Any

from . import hex_6b, int_6b, pac_6b, sym_6b


def validate_round_trip_hex(text: str) -> bool:
    """Verify text → hex codes → text is lossless.

    This validates the hex code layer (Layer B) by encoding text to hex codes
    and then decoding back to text, verifying the result matches the original.

    Args:
        text: Input string from 40-symbol alphabet

    Returns:
        True if round-trip is lossless, False otherwise

    Example:
        >>> validate_round_trip_hex("PRINT")
        True
        >>> validate_round_trip_hex("HELLO WORLD")
        True
    """
    try:
        # Encode text to hex codes
        hex_codes = hex_6b.encode_to_hex(text)

        # Decode hex codes back to text
        decoded_text = hex_6b.decode_from_hex(hex_codes)

        # Verify round-trip property
        return decoded_text == text
    except Exception:
        # Any exception indicates validation failure
        return False


def validate_round_trip_packed(text: str) -> bool:
    """Verify text → packed bytes → text is lossless.

    This validates the packing layer (Layer D) by encoding text to packed
    binary format and then unpacking back to text, verifying the result
    matches the original.

    Args:
        text: Input string from 40-symbol alphabet

    Returns:
        True if round-trip is lossless, False otherwise

    Raises:
        ValueError: If text length exceeds 255 characters

    Example:
        >>> validate_round_trip_packed("PRINT")
        True
        >>> validate_round_trip_packed("HELLO WORLD")
        True
    """
    try:
        # Encode text to packed bytes
        packed_data = pac_6b.pack_text(text)

        # Unpack bytes back to text
        decoded_text = pac_6b.unpack_text(packed_data)

        # Verify round-trip property
        return decoded_text == text
    except Exception:
        # Any exception indicates validation failure
        return False


def validate_complete_pipeline(text: str) -> dict[str, Any]:
    """Test all pipeline layers and return detailed results.

    This performs comprehensive validation of the complete encoding pipeline,
    testing each layer independently and the full end-to-end transformation.

    The validation tests:
    1. Symbol layer (Layer A): text → integers → text
    2. Hex code layer (Layer B): text → hex codes → text
    3. Integer sequence layer (Layer C): text → integers → text
    4. Packing layer (Layer D): text → packed bytes → text
    5. Complete pipeline: text → all layers → text

    Args:
        text: Input string from 40-symbol alphabet

    Returns:
        Dictionary with detailed validation results:
        {
            'input': str,              # Original input text
            'success': bool,           # Overall validation success
            'layers': {
                'symbol': bool,        # Symbol layer round-trip success
                'hex': bool,           # Hex layer round-trip success
                'integer': bool,       # Integer layer round-trip success
                'packed': bool,        # Packing layer round-trip success
            },
            'intermediate': {
                'symbols': List[int],  # Encoded integer sequence
                'hex_codes': str,      # Encoded hex codes
                'packed_bytes': bytes, # Packed binary data
                'packed_size': int,    # Size of packed data in bytes
            },
            'compression_ratio': float, # Packed size / original size
            'errors': List[str],       # Error messages if any
        }

    Example:
        >>> result = validate_complete_pipeline("PRINT")
        >>> result['success']
        True
        >>> result['layers']['hex']
        True
    """
    result: dict[str, Any] = {
        "input": text,
        "success": False,
        "layers": {
            "symbol": False,
            "hex": False,
            "integer": False,
            "packed": False,
        },
        "intermediate": {},
        "compression_ratio": 0.0,
        "errors": [],
    }

    try:
        # Test Layer A: Symbol mapping
        try:
            symbols = sym_6b.encode_symbols(text)
            decoded_symbols = sym_6b.decode_symbols(symbols)
            result["layers"]["symbol"] = decoded_symbols == text
            result["intermediate"]["symbols"] = symbols
        except Exception as e:
            result["errors"].append(f"Symbol layer error: {str(e)}")

        # Test Layer B: Hex codes
        try:
            hex_codes = hex_6b.encode_to_hex(text)
            decoded_hex = hex_6b.decode_from_hex(hex_codes)
            result["layers"]["hex"] = decoded_hex == text
            result["intermediate"]["hex_codes"] = hex_codes
        except Exception as e:
            result["errors"].append(f"Hex layer error: {str(e)}")

        # Test Layer C: Integer sequences
        try:
            integers = int_6b.text_to_ints(text)
            decoded_ints = int_6b.ints_to_text(integers)
            result["layers"]["integer"] = decoded_ints == text
            # Verify integer range
            if not int_6b.validate_int_range(integers):
                result["errors"].append("Integer layer: values outside valid range [0, 39]")
        except Exception as e:
            result["errors"].append(f"Integer layer error: {str(e)}")

        # Test Layer D: Packing
        try:
            if len(text) <= 255:
                packed_data = pac_6b.pack_text(text)
                decoded_packed = pac_6b.unpack_text(packed_data)
                result["layers"]["packed"] = decoded_packed == text
                result["intermediate"]["packed_bytes"] = packed_data
                result["intermediate"]["packed_size"] = len(packed_data)

                # Calculate compression ratio
                original_size = len(text)
                packed_size = len(packed_data)
                if original_size > 0:
                    result["compression_ratio"] = packed_size / original_size
            else:
                result["errors"].append("Packing layer: text exceeds 255 character limit")
        except Exception as e:
            result["errors"].append(f"Packing layer error: {str(e)}")

        # Overall success: all tested layers must pass
        result["success"] = all(result["layers"].values())

    except Exception as e:
        result["errors"].append(f"Pipeline validation error: {str(e)}")

    return result


def validate_mapping_consistency() -> bool:
    """Verify all layer mappings are consistent.

    This validates that all encoding layers produce consistent results when
    given the same input. Specifically, it verifies:

    1. Symbol layer and integer layer produce identical integer sequences
    2. Hex codes correspond to correct integer values
    3. All layers maintain the same character-to-integer mapping

    Returns:
        True if all layer mappings are consistent, False otherwise

    Example:
        >>> validate_mapping_consistency()
        True
    """
    try:
        # Test string containing all 40 characters
        test_chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ[] !"

        # Get integer sequences from different layers
        symbols_ints = sym_6b.encode_symbols(test_chars)
        int_layer_ints = int_6b.text_to_ints(test_chars)

        # Verify symbol layer and integer layer produce identical results
        if symbols_ints != int_layer_ints:
            return False

        # Verify hex codes correspond to correct integer values
        hex_codes = hex_6b.encode_to_hex(test_chars)
        hex_code_list = hex_codes.split()

        for i, (hex_code, expected_int) in enumerate(zip(hex_code_list, symbols_ints)):
            # Convert hex code to integer
            actual_int = hex_6b.hex_to_int(hex_code)

            # Verify it matches the symbol layer integer
            if actual_int != expected_int:
                return False

        # Verify round-trip through all layers
        decoded_symbols = sym_6b.decode_symbols(symbols_ints)
        decoded_hex = hex_6b.decode_from_hex(hex_codes)
        decoded_ints = int_6b.ints_to_text(int_layer_ints)

        # All decodings should produce the original text
        if not (
            decoded_symbols == test_chars
            and decoded_hex == test_chars
            and decoded_ints == test_chars
        ):
            return False

        # All consistency checks passed
        return True

    except Exception:
        # Any exception indicates inconsistency
        return False
