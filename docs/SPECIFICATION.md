# Character Mapping Specification

## Overview
This document defines a custom hexadecimal character encoding scheme for converting printable ASCII characters to a sequential hexadecimal code format (x00-x39). The mapping is organized in a 4-row by 10-column grid structure, providing consistent encoding for digits, uppercase letters, and common symbols.

## Character Map

### Row 0: Digits 1-0
| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 0 |
|---|---|---|---|---|---|---|---|---|---|
| x01 | x02 | x03 | x04 | x05 | x06 | x07 | x08 | x09 | x00 |

> **Note:** Row 0 uses a wrapped numbering scheme where 0 maps to x00 instead of x09, providing a natural representation for the digit zero.

### Row 1: Letters A-J
| A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|
| x10 | x11 | x12 | x13 | x14 | x15 | x16 | x17 | x18 | x19 |

### Row 2: Letters K-T
| K | L | M | N | O | P | Q | R | S | T |
|---|---|---|---|---|---|---|---|---|---|
| x20 | x21 | x22 | x23 | x24 | x25 | x26 | x27 | x28 | x29 |

### Row 3: Letters U-Z, Brackets, Space, and Exclamation
| U | V | W | X | Y | Z | [ | ] | Space | ! |
|---|---|---|---|---|---|---|---|---|---|
| x30 | x31 | x32 | x33 | x34 | x35 | x36 | x37 | x38 | x39 |

## Encoding Format
- **Code Pattern**: `x` followed by two hexadecimal digits (00-39)
- **Separator**: Space character between codes
- **Case Handling**: Only uppercase letters are supported; lowercase letters are treated as unknown characters
- **Unknown Characters**: Encoded as space (`x38`), which decodes back to a space character
- **Round-trip Guarantee**: Encode→decode is lossless for all supported characters, but lossy for unsupported characters (converted to spaces)

## Example

### Encoding
```
PRINT[HELLO WORLD]!
```

breaks down to:

| Character | Code | Character | Code |
|-----------|------|-----------|------|
| P | x19 | H | x11 |
| R | x1b | E | x0e |
| I | x12 | L | x15 |
| N | x17 | L | x15 |
| T | x1d | O | x18 |
| [ | x24 | (space) | x26 |
| | | W | x20 |
| | | O | x18 |
| | | R | x1b |
| | | L | x15 |
| | | D | x0d |
| | | ] | x25 |
| | | ! | x27 |

**Final Encoded String:**
```
x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27
```

### Decoding
The process reverses identically, converting each hexadecimal code back to its corresponding character.

## Implementation

A Python implementation is provided in the `src.encoding` package:

```python
from src.encoding import encode_to_hex, decode_from_hex

# Encode text to hexadecimal codes
encoded = encode_to_hex("PRINT[HELLO WORLD]!")
# Returns: "x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27"

# Decode hexadecimal codes to text
decoded = decode_from_hex("x19 x1b x12 x17 x1d x24 x11 x0e x15 x15 x18 x26 x20 x18 x1b x15 x0d x25 x27")
# Returns: "PRINT[HELLO WORLD]!"
```

## Testing

Comprehensive unit tests are available in the `tests/` directory. Run with:

```bash
pytest tests/
```

Tests cover:
- Encoding/decoding of the specification example
- Round-trip conversion for all supported characters
- Handling of unknown characters and edge cases
- Empty string handling
- Case sensitivity validation

## Supported Characters

**Total Characters:** 40

**Character Set:**
- Digits: `0-9`
- Uppercase Letters: `A-Z`
- Symbols: `[` `]` `Space` `!`

**Unsupported Characters:**
- Lowercase letters (a-z)
- All other ASCII and special characters
- All unsupported characters are encoded as space (`x38`)

---

*Version: 1.0*  
*Last Updated: 2025*
