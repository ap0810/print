"""
Quick demonstration of the print encoding system.

This script demonstrates basic hex code encoding using the new
src.encoding package structure.
"""

from src.encoding import decode_from_hex, encode_to_hex

# Demonstrate hex code encoding
text = "PRINT[HELLO WORLD]!"
print(f"Original text: {text}")

# Encode to hex codes
encoded = encode_to_hex(text)
print(f"Hex codes:     {encoded}")

# Decode back to text
decoded = decode_from_hex(encoded)
print(f"Decoded text:  {decoded}")

# Verify round-trip
assert decoded == text, "Round-trip failed!"
print("\n✓ Round-trip successful!")
