#!/usr/bin/env python3
"""
6-bit Binary Packing Layer (pac_6b.py)

This module implements the performance-critical 6-bit binary packing algorithm,
achieving ~25% size reduction by packing integer values (0-39) into 6 bits each
instead of 8 bits (full bytes).

The packing format is self-describing with a count prefix:
- Byte 0: Number of values packed (0-255)
- Bytes 1..n: Packed 6-bit values

Algorithm preserves the original implementation from 6bit_packer.py verbatim
to maintain proven correctness.
"""



def pack_6bit(values: list[int]) -> bytes:
    """
    Pack list of 6-bit integers (0–63) into raw bytes.
    Your alphabet uses 0–39, safely inside 6-bit domain.
    Stores the count of values in the first byte for accurate unpacking.
    """
    if len(values) > 255:
        raise ValueError("Cannot pack more than 255 values")

    bitbuf: int = 0
    bitcount: int = 0
    out: bytearray = bytearray()

    # Store count in first byte
    out.append(len(values))

    for v in values:
        if v < 0 or v > 63:
            raise ValueError(f"Value {v} out of 6-bit range")
        bitbuf = (bitbuf << 6) | v
        bitcount += 6

        # Flush bytes when we have >= 8 bits
        while bitcount >= 8:
            bitcount -= 8
            out.append((bitbuf >> bitcount) & 0xFF)

    # Flush remainder with left-aligned padding
    if bitcount > 0:
        out.append((bitbuf << (8 - bitcount)) & 0xFF)

    return bytes(out)


def unpack_6bit(data: bytes) -> list[int]:
    """
    Reverse pack_6bit() producing original 0–63 values.
    Reads the count from the first byte to know when to stop.
    """
    if len(data) == 0:
        return []

    count: int = int(data[0])
    bitbuf: int = 0
    bitcount: int = 0
    out: list[int] = []

    for b in data[1:]:
        bitbuf = (bitbuf << 8) | int(b)
        bitcount += 8

        while bitcount >= 6 and len(out) < count:
            bitcount -= 6
            v: int = (bitbuf >> bitcount) & 0x3F
            out.append(v)

    return out


def pack_text(text: str) -> bytes:
    """
    Convenience function: Convert text directly to packed bytes.

    This combines the symbol encoding and packing steps:
    text → integers → packed bytes

    Args:
        text: Input string from 40-symbol alphabet

    Returns:
        Packed binary data with count prefix

    Raises:
        ValueError: If text length exceeds 255 characters
    """
    from .sym_6b import encode_symbols

    integers = encode_symbols(text)
    return pack_6bit(integers)


def unpack_text(data: bytes) -> str:
    """
    Convenience function: Convert packed bytes directly to text.

    This combines the unpacking and symbol decoding steps:
    packed bytes → integers → text

    Args:
        data: Packed binary data with count prefix

    Returns:
        Decoded text string

    Raises:
        ValueError: If data is malformed
    """
    from .sym_6b import decode_symbols

    integers = unpack_6bit(data)
    return decode_symbols(integers)
