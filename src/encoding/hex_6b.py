"""Hexadecimal code layer for 6-bit encoding system.

This module provides human-readable hex code representation (xNN format)
for debugging and inspection. It builds on the symbol layer to provide
space-separated hex codes in the range x00-x39.

Format: xNN where NN is a two-digit hex representation of integers [0, 39]
Example: "PRINT" → "x19 x1b x12 x17 x1d"
"""

from . import sym_6b


def int_to_hex(value: int) -> str:
    """Convert integer (0-39) to hex code (x00-x39).

    Args:
        value: Integer in range [0, 39]

    Returns:
        Hex code string in format xNN (e.g., 'x00', 'x25', 'x39')

    Raises:
        ValueError: If value is outside valid range [0, 39]
    """
    if not (0 <= value <= 39):
        raise ValueError(f"Integer {value} outside valid range [0, 39]")

    return f"x{value:02x}"


def encode_to_hex(text: str) -> str:
    """Convert text to space-separated hex codes.

    Args:
        text: String containing characters from the 40-symbol alphabet

    Returns:
        Space-separated hex codes (e.g., 'x25 x27 x18')
        Unknown characters map to x38 (space)

    Example:
        >>> encode_to_hex("PRINT")
        'x19 x1b x12 x17 x1d'
    """
    # Use symbol layer to convert text to integers
    integers = sym_6b.encode_symbols(text)

    # Convert each integer to hex code
    hex_codes = [int_to_hex(value) for value in integers]

    # Join with spaces
    return " ".join(hex_codes)


def hex_to_int(hex_code: str) -> int:
    """Convert hex code to integer.

    Args:
        hex_code: Hex code string in format xNN (e.g., 'x00', 'x25')

    Returns:
        Integer value [0, 39]

    Raises:
        ValueError: If hex code format is invalid or value > 39
    """
    # Validate format: must start with 'x' and have exactly 2 hex digits
    if not hex_code.startswith("x") or len(hex_code) != 3:
        raise ValueError(f"Invalid hex code format: '{hex_code}' (expected xNN)")

    try:
        # Parse hex digits (characters after 'x')
        value = int(hex_code[1:], 16)
    except ValueError:
        raise ValueError(f"Invalid hex code format: '{hex_code}' (non-hex digits)")

    # Validate range
    if not (0 <= value <= 39):
        raise ValueError(f"Hex code '{hex_code}' represents {value}, outside valid range [0, 39]")

    return value


def decode_from_hex(hex_string: str) -> str:
    """Convert hex codes back to text.

    Args:
        hex_string: Space-separated hex codes (e.g., 'x25 x27 x18')

    Returns:
        Decoded text string

    Raises:
        ValueError: If any hex code is invalid or out of range
        KeyError: If any integer value doesn't map to a character

    Example:
        >>> decode_from_hex("x19 x1b x12 x17 x1d")
        'PRINT'
    """
    # Handle empty string
    if not hex_string.strip():
        return ""

    # Split on whitespace to get individual hex codes
    hex_codes = hex_string.split()

    # Convert each hex code to integer
    integers = [hex_to_int(code) for code in hex_codes]

    # Use symbol layer to convert integers to text
    return sym_6b.decode_symbols(integers)
