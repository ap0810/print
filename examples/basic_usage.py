"""
Basic Usage Example - Hex Code Layer

This example demonstrates the hex code layer (Layer B) of the encoding system.
The hex code layer provides human-readable xNN format codes for debugging
and inspection purposes.

Author: Adrian Paredez
Date: November 15, 2025
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.encoding import decode_from_hex, encode_to_hex


def main():
    """Demonstrate basic hex code encoding and decoding."""

    print("=" * 60)
    print("Basic Usage Example - Hex Code Layer")
    print("=" * 60)
    print()

    # Example 1: Simple text encoding
    print("Example 1: Simple Text")
    print("-" * 60)
    text1 = "HELLO"
    hex_codes1 = encode_to_hex(text1)
    decoded1 = decode_from_hex(hex_codes1)

    print(f"Original:  {text1}")
    print(f"Hex codes: {hex_codes1}")
    print(f"Decoded:   {decoded1}")
    print(f"Match:     {decoded1 == text1}")
    print()

    # Example 2: Text with numbers and symbols
    print("Example 2: Numbers and Symbols")
    print("-" * 60)
    text2 = "PRINT[HELLO WORLD]!"
    hex_codes2 = encode_to_hex(text2)
    decoded2 = decode_from_hex(hex_codes2)

    print(f"Original:  {text2}")
    print(f"Hex codes: {hex_codes2}")
    print(f"Decoded:   {decoded2}")
    print(f"Match:     {decoded2 == text2}")
    print()

    # Example 3: Numeric text
    print("Example 3: Numeric Text")
    print("-" * 60)
    text3 = "12345"
    hex_codes3 = encode_to_hex(text3)
    decoded3 = decode_from_hex(hex_codes3)

    print(f"Original:  {text3}")
    print(f"Hex codes: {hex_codes3}")
    print(f"Decoded:   {decoded3}")
    print(f"Match:     {decoded3 == text3}")
    print()

    # Example 4: Understanding hex code format
    print("Example 4: Hex Code Format Explanation")
    print("-" * 60)
    text4 = "ABC"
    hex_codes4 = encode_to_hex(text4)

    print(f"Text: {text4}")
    print(f"Hex:  {hex_codes4}")
    print()
    print("Each character maps to a hex code xNN where NN is 00-39:")
    print("  A → x10 (row 1, column 0)")
    print("  B → x11 (row 1, column 1)")
    print("  C → x12 (row 1, column 2)")
    print()

    # Example 5: Round-trip guarantee
    print("Example 5: Round-Trip Guarantee")
    print("-" * 60)
    test_strings = [
        "HELLO WORLD",
        "0123456789",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "[]!",
        "PRINT[TEST]!",
    ]

    all_passed = True
    for test_str in test_strings:
        encoded = encode_to_hex(test_str)
        decoded = decode_from_hex(encoded)
        passed = decoded == test_str
        all_passed = all_passed and passed
        status = "✓" if passed else "✗"
        print(f"{status} {test_str:30s} → {len(encoded.split()):2d} codes")

    print()
    if all_passed:
        print("✓ All round-trip tests passed!")
    else:
        print("✗ Some round-trip tests failed!")

    print()
    print("=" * 60)


if __name__ == "__main__":
    main()
