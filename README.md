# print

**A Five-Layer Character Encoding System**

**Author:** Adrian Paredez  
**Date:** November 15, 2025  
**Version:** 1.0.0

---

## Overview

`print` is a character encoding system that transforms a 40-symbol alphabet through a five-layer pipeline, from human-readable text to compressed binary format. The system provides multiple encoding layers, each serving different use cases from debugging to performance-critical storage.

### The Five-Layer Pipeline

```
Text → [Layer A] → Integers → [Layer B] → Hex Codes
                      ↓
                 [Layer C] → Integer Sequences
                      ↓
                 [Layer D] → 6-bit Packed Binary
                      ↓
                 [Layer E] → Validation
```

**Layer A (sym_6b):** Symbol-to-integer bijective mapping  
**Layer B (hex_6b):** Human-readable hex code representation (xNN format)  
**Layer C (int_6b):** Integer sequence operations  
**Layer D (pac_6b):** 6-bit binary packing for compression  
**Layer E (val_6b):** Round-trip validation and verification

---

## Quick Start

### Installation

1. Clone or download the project
2. Ensure Python 3.8+ is installed
3. (Optional) Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install dependencies (if any):

```bash
pip install -r requirements.txt
```

### Basic Usage

```python
from src.encoding import encode_pipeline, decode_pipeline

# Encode text to different layers
text = "HELLO WORLD"

# Layer A: Get integer representation
integers = encode_pipeline(text, target_layer='symbols')
# [17, 14, 21, 21, 24, 38, 32, 24, 27, 21, 13]

# Layer B: Get hex code representation
hex_codes = encode_pipeline(text, target_layer='hex')
# 'x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d'

# Layer D: Get compressed binary (default)
packed = encode_pipeline(text, target_layer='packed')
# b'\x0bE\xd5Y\xa6\x82\x18\xb5M\x00'

# Decode back to text
decoded = decode_pipeline(packed, source_layer='packed')
# 'HELLO WORLD'
```

---

## Supported Characters

The system supports a **40-symbol alphabet**:

- **Digits:** `0-9` (10 characters)
- **Uppercase Letters:** `A-Z` (26 characters)
- **Symbols:** `[`, `]`, `Space`, `!` (4 characters)

**Total:** 40 characters

### Character Mapping Grid (4×10)

| Row | Characters | Hex Codes |
|-----|------------|-----------|
| 0 | `1 2 3 4 5 6 7 8 9 0` | `x01-x09, x00` |
| 1 | `A B C D E F G H I J` | `x10-x19` |
| 2 | `K L M N O P Q R S T` | `x20-x29` |
| 3 | `U V W X Y Z [ ] Space !` | `x30-x39` |

---

## Layer-by-Layer Usage

### Layer A: Symbol Mapping (sym_6b)

Convert between characters and integers (0-39).

```python
from src.encoding import encode_symbols, decode_symbols

# Encode text to integers
integers = encode_symbols("PRINT")
# [25, 27, 18, 23, 29]

# Decode integers to text
text = decode_symbols([25, 27, 18, 23, 29])
# 'PRINT'
```

**Use Cases:**
- Direct integer manipulation
- Mathematical operations on text
- Custom encoding pipelines

### Layer B: Hex Code Representation (hex_6b)

Human-readable hex codes for debugging and inspection.

```python
from src.encoding import encode_to_hex, decode_from_hex

# Encode to hex codes
hex_codes = encode_to_hex("PRINT")
# 'x19 x1b x12 x17 x1d'

# Decode from hex codes
text = decode_from_hex("x19 x1b x12 x17 x1d")
# 'PRINT'
```

**Use Cases:**
- Debugging and logging
- Human-readable data inspection
- Documentation and examples

### Layer D: 6-bit Binary Packing (pac_6b)

Compressed binary format achieving ~25% size reduction.

```python
from src.encoding import pack_text, unpack_text, pack_6bit, unpack_6bit

# Pack text directly to bytes
packed = pack_text("PRINT")
# b'\x05f\xc4\xb7@'

# Unpack bytes back to text
text = unpack_text(packed)
# 'PRINT'

# Or work with integer sequences
integers = [25, 27, 18, 23, 29]
packed = pack_6bit(integers)
unpacked = unpack_6bit(packed)
# unpacked == integers
```

**Use Cases:**
- Storage optimization
- Network transmission
- Performance-critical applications

**Format:** First byte stores count (max 255 symbols), followed by 6-bit packed values.

---

## Round-Trip Guarantee

The system guarantees **lossless encoding and decoding** for all supported characters:

```python
from src.encoding import encode_pipeline, decode_pipeline

# Any supported text
original = "PRINT[HELLO WORLD]!"

# Encode through any layer
encoded = encode_pipeline(original, target_layer='packed')

# Decode back
decoded = decode_pipeline(encoded, source_layer='packed')

# Guarantee: decoded == original
assert decoded == original  # Always True for supported characters
```

### Unknown Character Handling

Characters outside the 40-symbol alphabet are **automatically converted to spaces**:

```python
from src.encoding import encode_symbols

# Lowercase letters are not supported
result = encode_symbols("Hello")
# [17, 38, 21, 21, 24]  # 'H' + space + 'LLO'

decoded = decode_symbols(result)
# 'H LLO'  # lowercase 'e' became a space
```

**Important:** The round-trip guarantee applies only to supported characters. Unsupported characters are lossy (converted to spaces).

### Validation

Use the validation layer to verify encoding correctness:

```python
from src.encoding.val_6b import (
    validate_round_trip_hex,
    validate_round_trip_packed,
    validate_complete_pipeline
)

# Validate hex layer round-trip
is_valid = validate_round_trip_hex("PRINT[HELLO]!")
# True

# Validate packed layer round-trip
is_valid = validate_round_trip_packed("PRINT[HELLO]!")
# True

# Complete pipeline validation with detailed results
results = validate_complete_pipeline("PRINT[HELLO]!")
# {
#     'original': 'PRINT[HELLO]!',
#     'hex_valid': True,
#     'packed_valid': True,
#     'all_valid': True
# }
```

---

## Examples

### Example 1: Specification Reference

The canonical example from the specification:

```python
from src.encoding import encode_to_hex, decode_from_hex

text = "PRINT[HELLO WORLD]!"
hex_codes = encode_to_hex(text)

print(hex_codes)
# x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27
```

### Example 2: Complete Pipeline

Transform text through all layers:

```python
from src.encoding import encode_pipeline

text = "HELLO"

# Layer A: Symbols
symbols = encode_pipeline(text, target_layer='symbols')
print(f"Symbols: {symbols}")
# Symbols: [17, 14, 21, 21, 24]

# Layer B: Hex codes
hex_codes = encode_pipeline(text, target_layer='hex')
print(f"Hex: {hex_codes}")
# Hex: x11 x0e x15 x15 x18

# Layer D: Packed binary
packed = encode_pipeline(text, target_layer='packed')
print(f"Packed: {packed.hex()}")
# Packed: 0545d55980

print(f"Compression: {len(text)} chars → {len(packed)} bytes")
# Compression: 5 chars → 5 bytes (25% reduction for longer texts)
```

### Example 3: Round-Trip Verification

```python
from src.encoding import encode_pipeline, decode_pipeline

# Test with all supported characters
alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ[]! "

# Encode and decode
packed = encode_pipeline(alphabet, target_layer='packed')
recovered = decode_pipeline(packed, source_layer='packed')

# Verify lossless transformation
assert recovered == alphabet
print("✓ Round-trip successful!")
```

---

## Project Structure

```
print/
├── src/
│   └── encoding/          # Main package
│       ├── __init__.py    # Pipeline orchestration
│       ├── sym_6b.py      # Layer A: Symbol mapping
│       ├── hex_6b.py      # Layer B: Hex codes
│       ├── int_6b.py      # Layer C: Integer sequences
│       ├── pac_6b.py      # Layer D: 6-bit packing
│       └── val_6b.py      # Layer E: Validation
├── tests/                 # Test suite
├── examples/              # Usage examples
├── docs/                  # Technical documentation
│   ├── ARCHITECTURE.md    # Pipeline architecture
│   ├── SPECIFICATION.md   # Technical specification
│   └── MATHEMATICAL_FOUNDATION.md  # Theory
├── main.py                # Quick demo
└── README.md              # This file
```

---

## Documentation

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Detailed pipeline architecture and layer design
- **[SPECIFICATION.md](docs/SPECIFICATION.md)** - Complete technical specification
- **[MATHEMATICAL_FOUNDATION.md](docs/MATHEMATICAL_FOUNDATION.md)** - Mathematical theory, proofs, and comparison of encoding strategies

---

## Testing

Run the complete test suite:

```bash
# Run all tests
python -m pytest tests/

# Run specific layer tests
python -m pytest tests/test_sym_6b.py
python -m pytest tests/test_hex_6b.py
python -m pytest tests/test_pac_6b.py

# Run pipeline integration tests
python -m pytest tests/test_pipeline.py
```

---

## Performance Characteristics

### Compression Ratio

6-bit packing achieves approximately **25% size reduction**:

- **Uncompressed:** 1 byte per character (8 bits)
- **Packed:** 0.75 bytes per character (6 bits)
- **Overhead:** 1 byte count prefix

### Speed

All layers operate in **O(n)** time complexity where n is the input length.

### Limitations

- **Maximum length:** 255 symbols per packed sequence (count byte limit)
- **Alphabet size:** Fixed at 40 characters
- **Case sensitivity:** Only uppercase letters supported

---

## Repository

**GitHub:** [https://github.com/ap0810/print](https://github.com/ap0810/print)

---

## License

MIT License - See LICENSE file for details

---

## Contact

**Author:** Adrian Paredez  
**Project:** print  
**Version:** 1.0.0  
**Date:** November 15, 2025

---

## Acknowledgments

This encoding system implements a custom 40-symbol alphabet with bijective mapping, human-readable hex representation, and efficient 6-bit binary packing. The five-layer architecture provides flexibility for different use cases while maintaining a lossless round-trip guarantee for all supported characters.
