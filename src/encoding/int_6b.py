"""Integer sequence layer for 6-bit encoding system.

This module provides a direct text-to-integer sequence interface, serving as
a thin wrapper around the symbol layer. While technically redundant with sym_6b,
it exists as a semantic marker identifying integer sequences as a first-class
pipeline stage.

This layer provides:
- Direct text-to-integers conversion
- Direct integers-to-text conversion
- Integer range validation
"""


from . import sym_6b


def text_to_ints(text: str) -> list[int]:
    """Convert text directly to integer list.

    This is a convenience wrapper around sym_6b.encode_symbols() that provides
    a semantic interface for users who think in terms of integer sequences
    rather than character mappings.

    Args:
        text: String containing characters from the 40-symbol alphabet

    Returns:
        List of integers [0, 39], one per character.
        Unknown characters map to 38 (space)

    Example:
        >>> text_to_ints("HELLO")
        [17, 14, 21, 21, 24]
    """
    return sym_6b.encode_symbols(text)


def ints_to_text(values: list[int]) -> str:
    """Convert integer list directly to text.

    This is a convenience wrapper around sym_6b.decode_symbols() that provides
    a semantic interface for users working with integer sequences.

    Args:
        values: List of integers in range [0, 39]

    Returns:
        Decoded text string

    Raises:
        KeyError: If any value is outside valid range [0, 39]

    Example:
        >>> ints_to_text([17, 14, 21, 21, 24])
        'HELLO'
    """
    return sym_6b.decode_symbols(values)


def validate_int_range(values: list[int]) -> bool:
    """Verify all values are in valid range [0, 39].

    Args:
        values: List of integers to validate

    Returns:
        True if all values are in range [0, 39], False otherwise

    Example:
        >>> validate_int_range([0, 10, 39])
        True
        >>> validate_int_range([0, 10, 40])
        False
    """
    return all(0 <= value <= 39 for value in values)
