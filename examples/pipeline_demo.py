"""
Pipeline Demonstration - Complete Five-Layer Encoding

This example demonstrates the complete encoding pipeline from text through
all five layers to packed binary format, showing each layer's output and
demonstrating the round-trip guarantee.

The five layers are:
- Layer A (sym_6b): Symbol-to-integer bijective mapping
- Layer B (hex_6b): Human-readable hex code representation
- Layer C (int_6b): Integer sequence operations
- Layer D (pac_6b): 6-bit binary packing
- Layer E (val_6b): Round-trip validation

Author: Adrian Paredez
Date: November 15, 2025
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.encoding import (
    decode_from_hex,
    decode_pipeline,
    decode_symbols,
    encode_pipeline,
    encode_symbols,
    encode_to_hex,
    pack_text,
    unpack_text,
)


def display_bytes(data: bytes, max_bytes: int = 16) -> str:
    """Format bytes for display with hex representation."""
    hex_str = " ".join(f"{b:02x}" for b in data[:max_bytes])
    if len(data) > max_bytes:
        hex_str += f" ... ({len(data)} bytes total)"
    return hex_str


def demonstrate_layer_by_layer(text: str):
    """Demonstrate encoding through each layer step by step."""

    print(f"Input Text: '{text}'")
    print(f"Length: {len(text)} characters")
    print()

    # Layer A: Symbol-to-integer mapping
    print("Layer A: Symbol Mapping (sym_6b)")
    print("-" * 60)
    integers = encode_symbols(text)
    print(f"Integers: {integers}")
    print("Range: [0, 39] for 40-symbol alphabet")
    print(f"Length: {len(integers)} integers")
    print()

    # Layer B: Hex code representation
    print("Layer B: Hex Code Representation (hex_6b)")
    print("-" * 60)
    hex_codes = encode_to_hex(text)
    print(f"Hex codes: {hex_codes}")
    print("Format: xNN where NN ∈ [00, 39]")
    print(f"Length: {len(hex_codes)} characters ({len(hex_codes.split())} codes)")
    print()

    # Layer D: 6-bit binary packing
    print("Layer D: 6-bit Binary Packing (pac_6b)")
    print("-" * 60)
    packed = pack_text(text)
    print(f"Packed bytes: {display_bytes(packed)}")
    print(f"Binary size: {len(packed)} bytes")
    print(f"Compression: {len(text)} chars → {len(packed)} bytes")
    print(f"Ratio: {len(packed) / len(text):.2f} (6/8 = 0.75 theoretical)")
    print()

    return integers, hex_codes, packed


def demonstrate_round_trip(text: str, integers, hex_codes, packed):
    """Demonstrate decoding from each layer back to original text."""

    print("Round-Trip Decoding")
    print("=" * 60)
    print()

    # Decode from Layer A (integers)
    print("From Layer A (integers):")
    decoded_from_ints = decode_symbols(integers)
    print(f"  Decoded: '{decoded_from_ints}'")
    print(
        f"  Match: {decoded_from_ints == text} ✓"
        if decoded_from_ints == text
        else f"  Match: {decoded_from_ints == text} ✗"
    )
    print()

    # Decode from Layer B (hex codes)
    print("From Layer B (hex codes):")
    decoded_from_hex = decode_from_hex(hex_codes)
    print(f"  Decoded: '{decoded_from_hex}'")
    print(
        f"  Match: {decoded_from_hex == text} ✓"
        if decoded_from_hex == text
        else f"  Match: {decoded_from_hex == text} ✗"
    )
    print()

    # Decode from Layer D (packed binary)
    print("From Layer D (packed binary):")
    decoded_from_packed = unpack_text(packed)
    print(f"  Decoded: '{decoded_from_packed}'")
    print(
        f"  Match: {decoded_from_packed == text} ✓"
        if decoded_from_packed == text
        else f"  Match: {decoded_from_packed == text} ✗"
    )
    print()


def demonstrate_pipeline_interface():
    """Demonstrate the unified pipeline interface."""

    print("Unified Pipeline Interface")
    print("=" * 60)
    print()

    text = "HELLO WORLD"
    print(f"Original: '{text}'")
    print()

    # Encode to different layers
    print("Encoding to different layers:")
    print("-" * 60)

    symbols = encode_pipeline(text, target_layer="symbols")
    print(f"symbols:  {symbols}")

    hex_codes = encode_pipeline(text, target_layer="hex")
    print(f"hex:      {hex_codes}")

    packed = encode_pipeline(text, target_layer="packed")
    print(f"packed:   {display_bytes(packed)}")
    print()

    # Decode from different layers
    print("Decoding from different layers:")
    print("-" * 60)

    from_symbols = decode_pipeline(symbols, source_layer="symbols")
    print(f"From symbols: '{from_symbols}' {'✓' if from_symbols == text else '✗'}")

    from_hex = decode_pipeline(hex_codes, source_layer="hex")
    print(f"From hex:     '{from_hex}' {'✓' if from_hex == text else '✗'}")

    from_packed = decode_pipeline(packed, source_layer="packed")
    print(f"From packed:  '{from_packed}' {'✓' if from_packed == text else '✗'}")
    print()


def main():
    """Run complete pipeline demonstration."""

    print("=" * 60)
    print("Complete Pipeline Demonstration")
    print("=" * 60)
    print()

    # Example 1: Canonical specification example
    print("Example 1: Specification Reference")
    print("=" * 60)
    text1 = "PRINT[HELLO WORLD]!"
    integers1, hex_codes1, packed1 = demonstrate_layer_by_layer(text1)
    demonstrate_round_trip(text1, integers1, hex_codes1, packed1)
    print()

    # Example 2: Simple text
    print("Example 2: Simple Text")
    print("=" * 60)
    text2 = "HELLO"
    integers2, hex_codes2, packed2 = demonstrate_layer_by_layer(text2)
    demonstrate_round_trip(text2, integers2, hex_codes2, packed2)
    print()

    # Example 3: Unified pipeline interface
    demonstrate_pipeline_interface()

    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print()
    print("The encoding pipeline transforms text through five layers:")
    print("  1. Symbol mapping: Characters → Integers [0, 39]")
    print("  2. Hex codes: Human-readable xNN format")
    print("  3. Integer sequences: Direct integer representation")
    print("  4. Binary packing: 6-bit compression (25% size reduction)")
    print("  5. Validation: Round-trip guarantee verification")
    print()
    print("All layers preserve information (lossless encoding).")
    print("Round-trip property: decode(encode(text)) = text")
    print()
    print("✓ Pipeline demonstration complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
