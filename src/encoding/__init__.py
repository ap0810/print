"""
print - Character Encoding System

A five-layer encoding pipeline for a 40-symbol alphabet:
- Layer A (sym_6b): Symbol-to-integer bijective mapping
- Layer B (hex_6b): Human-readable hex code representation
- Layer C (int_6b): Integer sequence operations
- Layer D (pac_6b): 6-bit binary packing
- Layer E (val_6b): Round-trip validation

Author: Adrian Paredez
Date: November 15, 2025
"""

from typing import Any

# Layer B: Hex code representation
from .hex_6b import decode_from_hex, encode_to_hex

# Layer D: 6-bit binary packing
from .pac_6b import pack_6bit, pack_text, unpack_6bit, unpack_text

# Layer A: Symbol mapping
from .sym_6b import decode_symbols, encode_symbols

__version__ = "1.0.0"
__author__ = "Adrian Paredez"

__all__ = [
    # Layer A exports
    "encode_symbols",
    "decode_symbols",
    # Layer B exports
    "encode_to_hex",
    "decode_from_hex",
    # Layer D exports
    "pack_6bit",
    "unpack_6bit",
    "pack_text",
    "unpack_text",
    # Pipeline orchestration
    "encode_pipeline",
    "decode_pipeline",
]


def encode_pipeline(text: str, target_layer: str = "packed") -> Any:
    """Encode text through pipeline to specified layer.

    This function provides a unified interface for encoding text through
    the five-layer pipeline, stopping at the specified target layer.

    Args:
        text: Input string from 40-symbol alphabet
        target_layer: Target encoding layer, one of:
            - 'symbols': List of integers [0, 39]
            - 'hex': Space-separated hex codes (e.g., 'x19 x1b x12')
            - 'integers': List of integers [0, 39] (alias for 'symbols')
            - 'packed': Binary packed bytes (default)

    Returns:
        Encoded representation at target layer:
        - 'symbols'/'integers': List[int]
        - 'hex': str
        - 'packed': bytes

    Raises:
        ValueError: If target_layer is invalid

    Examples:
        >>> encode_pipeline("HELLO", target_layer='symbols')
        [17, 14, 21, 21, 24]

        >>> encode_pipeline("HELLO", target_layer='hex')
        'x11 x0e x15 x15 x18'

        >>> encode_pipeline("HELLO", target_layer='packed')
        b'\\x05E\\xd5Y\\x80'
    """
    # Validate target layer
    valid_layers = {"symbols", "hex", "integers", "packed"}
    if target_layer not in valid_layers:
        raise ValueError(
            f"Invalid target_layer '{target_layer}'. "
            f"Must be one of: {', '.join(sorted(valid_layers))}"
        )

    # Route to appropriate encoding layer
    if target_layer in ("symbols", "integers"):
        # Layer A/C: Symbol-to-integer mapping
        return encode_symbols(text)

    elif target_layer == "hex":
        # Layer B: Hex code representation
        return encode_to_hex(text)

    elif target_layer == "packed":
        # Layer D: 6-bit binary packing
        return pack_text(text)

    # Should never reach here due to validation above
    raise ValueError(f"Unhandled target_layer: {target_layer}")


def decode_pipeline(data: Any, source_layer: str = "packed") -> str:
    """Decode from specified layer back to text.

    This function provides a unified interface for decoding data from
    any layer of the pipeline back to the original text representation.

    Args:
        data: Encoded data from source layer:
            - For 'symbols'/'integers': List[int]
            - For 'hex': str (space-separated hex codes)
            - For 'packed': bytes
        source_layer: Source encoding layer, one of:
            - 'symbols': List of integers [0, 39]
            - 'hex': Space-separated hex codes
            - 'integers': List of integers [0, 39] (alias for 'symbols')
            - 'packed': Binary packed bytes (default)

    Returns:
        Decoded text string

    Raises:
        ValueError: If source_layer is invalid or data is malformed
        TypeError: If data type doesn't match source_layer

    Examples:
        >>> decode_pipeline([17, 14, 21, 21, 24], source_layer='symbols')
        'HELLO'

        >>> decode_pipeline('x11 x0e x15 x15 x18', source_layer='hex')
        'HELLO'

        >>> decode_pipeline(b'\\x05E\\xd5Y\\x80', source_layer='packed')
        'HELLO'
    """
    # Validate source layer
    valid_layers = {"symbols", "hex", "integers", "packed"}
    if source_layer not in valid_layers:
        raise ValueError(
            f"Invalid source_layer '{source_layer}'. "
            f"Must be one of: {', '.join(sorted(valid_layers))}"
        )

    # Route to appropriate decoding layer
    if source_layer in ("symbols", "integers"):
        # Layer A/C: Integer-to-symbol mapping
        if not isinstance(data, list):
            raise TypeError(
                f"Expected list for source_layer '{source_layer}', got {type(data).__name__}"
            )
        return decode_symbols(data)

    elif source_layer == "hex":
        # Layer B: Hex code decoding
        if not isinstance(data, str):
            raise TypeError(f"Expected str for source_layer 'hex', got {type(data).__name__}")
        return decode_from_hex(data)

    elif source_layer == "packed":
        # Layer D: 6-bit binary unpacking
        if not isinstance(data, bytes):
            raise TypeError(f"Expected bytes for source_layer 'packed', got {type(data).__name__}")
        return unpack_text(data)

    # Should never reach here due to validation above
    raise ValueError(f"Unhandled source_layer: {source_layer}")
