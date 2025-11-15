# Architecture Documentation

**Project Name**: print  
**Author**: Adrian Paredez  
**Date**: November 15, 2025

## Overview

The "print" character encoding system implements a five-layer pipeline architecture that transforms a 40-symbol alphabet through progressive abstraction layers. Each layer serves a distinct purpose and can be used independently or as part of the complete pipeline.

## Five-Layer Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    INPUT: Text String                           │
│                    (40-symbol alphabet)                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer A: Symbol Mapping (sym_6b.py)                            │
│  ─────────────────────────────────────────────────────────────  │
│  Purpose: Bijective character-to-integer mapping                │
│  Input:   Text string (e.g., "HELLO")                           │
│  Output:  Integer list (e.g., [17, 14, 21, 21, 24])             │
│  Use Case: Foundation for all other layers                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer B: Hex Code Representation (hex_6b.py)                   │
│  ─────────────────────────────────────────────────────────────  │
│  Purpose: Human-readable debugging format                       │
│  Input:   Text string or integer list                           │
│  Output:  Hex codes (e.g., "x11 x0e x15 x15 x18")               │
│  Use Case: Debugging, logging, manual inspection                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer C: Integer Sequence (int_6b.py)                          │
│  ─────────────────────────────────────────────────────────────  │
│  Purpose: Direct integer sequence interface                     │
│  Input:   Text string or hex codes                              │
│  Output:  Integer list (0-39 range)                             │
│  Use Case: Performance-oriented direct path                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer D: 6-bit Binary Packing (pac_6b.py)                      │
│  ─────────────────────────────────────────────────────────────  │
│  Purpose: Compressed binary storage                             │
│  Input:   Integer list (max 255 values)                         │
│  Output:  Packed bytes (6 bits per symbol)                      │
│  Use Case: Storage, transmission, performance-critical ops      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Layer E: Validation (val_6b.py)                                │
│  ─────────────────────────────────────────────────────────────  │
│  Purpose: Round-trip verification and correctness validation    │
│  Input:   Original text + encoded data                          │
│  Output:  Validation results (boolean + details)                │
│  Use Case: Testing, verification, quality assurance             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
                  OUTPUT: Encoded Data
```

## Layer Details

### Layer A: Symbol Mapping (sym_6b.py)

**Mathematical Foundation**: Implements a bijective function f: Σ → ℤ₄₀ where Σ is the 40-symbol alphabet.

**Key Functions**:
- `char_to_int(char: str) -> int`: Convert single character to integer (0-39)
- `int_to_char(value: int) -> str`: Convert integer to character
- `encode_symbols(text: str) -> List[int]`: Convert text to integer list
- `decode_symbols(values: List[int]) -> str`: Convert integer list to text
- `validate_mapping() -> None`: Verify mapping consistency

**Data Structures**:
- `CHAR_TO_INT`: Forward mapping dictionary (O(1) lookup)
- `INT_TO_CHAR`: Reverse mapping dictionary (O(1) lookup)

**Properties**:
- Bijective mapping for all 40 supported characters
- Unknown characters map to space (integer 38)
- Length preservation: |output| = |input|

**Use Cases**:
- Foundation for all encoding operations
- Direct character-integer conversion
- Alphabet validation

---

### Layer B: Hex Code Representation (hex_6b.py)

**Purpose**: Provides human-readable xNN format for debugging and inspection.

**Key Functions**:
- `encode_to_hex(text: str) -> str`: Convert text to space-separated hex codes
- `decode_from_hex(hex_string: str) -> str`: Convert hex codes back to text
- `int_to_hex(value: int) -> str`: Convert integer to hex code (x00-x39)
- `hex_to_int(hex_code: str) -> int`: Convert hex code to integer

**Format Specification**:
- Pattern: `x` followed by two hex digits (00-39)
- Separator: Space character between codes
- Example: "HELLO" → "x11 x0e x15 x15 x18"

**Properties**:
- Round-trip guarantee: decode(encode(x)) = x
- 4× size expansion vs. packed format
- Human-readable and printable

**Use Cases**:
- Debugging and development
- Logging and monitoring
- Manual verification
- Documentation examples

---

### Layer C: Integer Sequence (int_6b.py)

**Purpose**: Direct text-to-integer conversion interface.

**Key Functions**:
- `text_to_ints(text: str) -> List[int]`: Convert text to integer list
- `ints_to_text(values: List[int]) -> str`: Convert integer list to text
- `validate_int_range(values: List[int]) -> bool`: Verify valid range (0-39)

**Properties**:
- Thin wrapper around Layer A
- Explicit semantic marker for integer sequence stage
- Range validation included

**Use Cases**:
- Performance-oriented applications
- Direct integer manipulation
- Batch processing
- Future SIMD optimizations

---

### Layer D: 6-bit Binary Packing (pac_6b.py)

**Purpose**: Compressed binary storage achieving ~25% size reduction.

**Key Functions**:
- `pack_6bit(values: List[int]) -> bytes`: Pack integers into 6-bit format
- `unpack_6bit(data: bytes) -> List[int]`: Unpack 6-bit data to integers
- `pack_text(text: str) -> bytes`: Convenience text-to-bytes
- `unpack_text(data: bytes) -> str`: Convenience bytes-to-text

**Binary Format**:
```
┌─────────────┬──────────────────────────────────────┐
│  Byte 0     │  Bytes 1..n                          │
│  Count (N)  │  Packed 6-bit values                 │
│  [0..255]   │  ⌈N × 6 / 8⌉ bytes                   │
└─────────────┴──────────────────────────────────────┘
```

**Algorithm Properties**:
- Self-describing format (count prefix)
- Left-aligned bit packing
- Deterministic encoding
- Compression ratio: 0.75 (6/8)

**Constraints**:
- Maximum 255 symbols per pack operation
- Count stored in first byte

**Use Cases**:
- Storage optimization
- Network transmission
- Performance-critical operations
- Binary file formats

---

### Layer E: Validation (val_6b.py)

**Purpose**: Runtime verification of round-trip invariants and correctness.

**Key Functions**:
- `validate_round_trip_hex(text: str) -> bool`: Verify hex layer round-trip
- `validate_round_trip_packed(text: str) -> bool`: Verify packing layer round-trip
- `validate_complete_pipeline(text: str) -> Dict[str, Any]`: Test all layers
- `validate_mapping_consistency() -> bool`: Verify cross-layer consistency

**Validation Levels**:
1. **Layer-specific**: Individual layer round-trips
2. **Complete pipeline**: End-to-end transformation
3. **Mapping consistency**: Cross-layer bijection verification

**Properties**:
- Executable specifications
- Detailed error reporting
- Fault localization support

**Use Cases**:
- Testing and verification
- Quality assurance
- Regression detection
- Correctness proofs

## Layer Interactions

### Forward Pipeline (Encoding)

```
Text → Layer A → Integers → Layer D → Packed Bytes
  ↓
  └─→ Layer B → Hex Codes (for debugging)
```

### Reverse Pipeline (Decoding)

```
Packed Bytes → Layer D → Integers → Layer A → Text
                                        ↑
                         Hex Codes → Layer B ─┘
```

### Independent Layer Usage

Each layer can be used independently:

```python
from src.encoding import encode_symbols, decode_symbols
from src.encoding import encode_to_hex, decode_from_hex
from src.encoding import pack_text, unpack_text

# Use Layer A directly
integers = encode_symbols("HELLO")

# Use Layer B for debugging
hex_codes = encode_to_hex("HELLO")

# Use Layer D for compression
packed = pack_text("HELLO")
```

## Package Interface

The `src.encoding` package provides both low-level layer access and high-level pipeline orchestration:

### Low-Level Interface (Direct Layer Access)

```python
from src.encoding import (
    encode_symbols, decode_symbols,  # Layer A
    encode_to_hex, decode_from_hex,  # Layer B
    pack_6bit, unpack_6bit,          # Layer D
    pack_text, unpack_text           # Layer D convenience
)
```

### High-Level Interface (Pipeline Orchestration)

```python
from src.encoding import encode_pipeline, decode_pipeline

# Encode to specific layer
hex_output = encode_pipeline("HELLO", target_layer='hex')
packed_output = encode_pipeline("HELLO", target_layer='packed')

# Decode from specific layer
text = decode_pipeline(packed_output, source_layer='packed')
```

## Design Principles

### Separation of Concerns
Each layer handles a single responsibility:
- Layer A: Character mapping
- Layer B: Human readability
- Layer C: Integer interface
- Layer D: Compression
- Layer E: Validation

### Explicit Interfaces
Layer boundaries are explicit with clear input/output contracts.

### Composability
Layers can be used independently or composed into pipelines.

### Correctness First
Validation infrastructure ensures round-trip guarantees.

### Performance Options
Multiple paths available (hex for debugging, packed for performance).

## Error Handling

### Unknown Characters
- Default: Map to space (integer 38)
- Behavior: Lenient, deterministic
- Future: Optional strict mode

### Invalid Input
- Hex codes: Format validation (xNN pattern)
- Integers: Range validation (0-39)
- Packed data: Count-based bounds checking

### Exception Types

The system uses standard Python exceptions for error handling:

- **ValueError**: Raised for invalid input values, format errors, or out-of-range values
  - Invalid hex code format (e.g., "x99" or "abc")
  - Integer values outside [0, 39] range
  - Text length exceeding 255 characters for packing
  
- **KeyError**: Raised when attempting to decode invalid integer values
  - Integer value outside [0, 39] range in decode operations
  - Missing mapping in reverse lookup

**Example Error Handling:**
```python
from src.encoding import encode_to_hex, decode_from_hex

try:
    # This will raise ValueError for invalid format
    decode_from_hex("invalid")
except ValueError as e:
    print(f"Invalid hex code: {e}")

try:
    # This will raise KeyError for out-of-range value
    from src.encoding.sym_6b import int_to_char
    int_to_char(99)
except KeyError as e:
    print(f"Invalid integer value: {e}")
```

## Performance Characteristics

| Layer | Operation | Complexity | Size Impact |
|-------|-----------|------------|-------------|
| A | encode/decode | O(n) | 1× (baseline) |
| B | encode/decode | O(n) | 4× (expansion) |
| C | encode/decode | O(n) | 1× (baseline) |
| D | pack/unpack | O(n) | 0.75× (compression) |
| E | validate | O(n) | N/A (verification) |

## Future Extensions

### Potential Enhancements
- Strict validation mode
- Multi-byte count for >255 symbols
- Format versioning
- Error detection (CRC/checksum)
- Streaming interfaces
- SIMD optimizations

### Extensibility Points
- Alternative bit widths (_5b, _8b modules)
- Additional compression algorithms
- Custom validation predicates
- Performance profiling hooks

---

*For detailed specifications, see SPECIFICATION.md*  
*For mathematical foundations, see MATHEMATICAL_FOUNDATION.md*
