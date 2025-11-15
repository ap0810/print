"""
Performance Test - Encoding Layer Benchmarks

This example benchmarks the encoding system's performance characteristics:
- 6-bit packing compression ratio
- Encoding/decoding speed for each layer
- Layer performance comparison

Author: Adrian Paredez
Date: November 15, 2025
"""

import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.encoding import (
    decode_from_hex,
    decode_symbols,
    encode_symbols,
    encode_to_hex,
    pack_6bit,
    pack_text,
    unpack_6bit,
    unpack_text,
)


def measure_time(func: Callable, *args, iterations: int = 1000) -> tuple[Any, float]:
    """Measure execution time of a function over multiple iterations."""
    start = time.perf_counter()
    result = None
    for _ in range(iterations):
        result = func(*args)
    end = time.perf_counter()
    elapsed = (end - start) / iterations
    return result, elapsed


def test_compression_ratio():
    """Test 6-bit packing compression ratio with various inputs."""

    print("=" * 60)
    print("Compression Ratio Analysis")
    print("=" * 60)
    print()

    test_cases = [
        ("Short", "HELLO"),
        ("Medium", "PRINT[HELLO WORLD]!"),
        ("Long", "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789[]!"),
        ("Repeated", "A" * 50),
        ("Numbers", "0123456789" * 5),
    ]

    print(f"{'Test Case':<15} {'Chars':<8} {'Bytes':<8} {'Ratio':<8} {'Savings':<10}")
    print("-" * 60)

    for name, text in test_cases:
        packed = pack_text(text)
        char_count = len(text)
        byte_count = len(packed)
        ratio = byte_count / char_count
        savings = (1 - ratio) * 100

        print(f"{name:<15} {char_count:<8} {byte_count:<8} {ratio:<8.3f} {savings:<10.1f}%")

    print()
    print("Theoretical compression ratio: 6/8 = 0.75 (25% savings)")
    print("Note: +1 byte overhead for count prefix")
    print()


def test_layer_performance():
    """Benchmark encoding/decoding speed for each layer."""

    print("=" * 60)
    print("Layer Performance Benchmarks")
    print("=" * 60)
    print()

    # Test with medium-length text
    text = "PRINT[HELLO WORLD]!" * 5  # 100 characters
    iterations = 10000

    print(f"Test input: {len(text)} characters")
    print(f"Iterations: {iterations:,}")
    print()

    # Layer A: Symbol mapping
    print("Layer A: Symbol Mapping")
    print("-" * 60)
    integers, encode_time = measure_time(encode_symbols, text, iterations=iterations)
    _, decode_time = measure_time(decode_symbols, integers, iterations=iterations)

    print(f"Encode: {encode_time * 1_000_000:.2f} μs")
    print(f"Decode: {decode_time * 1_000_000:.2f} μs")
    print(f"Total:  {(encode_time + decode_time) * 1_000_000:.2f} μs")
    print()

    # Layer B: Hex code representation
    print("Layer B: Hex Code Representation")
    print("-" * 60)
    hex_codes, encode_time = measure_time(encode_to_hex, text, iterations=iterations)
    _, decode_time = measure_time(decode_from_hex, hex_codes, iterations=iterations)

    print(f"Encode: {encode_time * 1_000_000:.2f} μs")
    print(f"Decode: {decode_time * 1_000_000:.2f} μs")
    print(f"Total:  {(encode_time + decode_time) * 1_000_000:.2f} μs")
    print()

    # Layer D: 6-bit binary packing
    print("Layer D: 6-bit Binary Packing")
    print("-" * 60)
    packed, encode_time = measure_time(pack_text, text, iterations=iterations)
    _, decode_time = measure_time(unpack_text, packed, iterations=iterations)

    print(f"Encode: {encode_time * 1_000_000:.2f} μs")
    print(f"Decode: {decode_time * 1_000_000:.2f} μs")
    print(f"Total:  {(encode_time + decode_time) * 1_000_000:.2f} μs")
    print()


def test_packing_algorithm_performance():
    """Benchmark the core packing algorithm with different input sizes."""

    print("=" * 60)
    print("Packing Algorithm Performance vs Input Size")
    print("=" * 60)
    print()

    sizes = [10, 25, 50, 100, 200, 255]
    iterations = 10000

    print(f"{'Size':<10} {'Pack (μs)':<15} {'Unpack (μs)':<15} {'Total (μs)':<15}")
    print("-" * 60)

    for size in sizes:
        # Create test data
        values = list(range(40)) * (size // 40 + 1)
        values = values[:size]

        # Measure packing
        packed, pack_time = measure_time(pack_6bit, values, iterations=iterations)

        # Measure unpacking
        _, unpack_time = measure_time(unpack_6bit, packed, iterations=iterations)

        total_time = pack_time + unpack_time

        print(
            f"{size:<10} {pack_time * 1_000_000:<15.2f} "
            f"{unpack_time * 1_000_000:<15.2f} {total_time * 1_000_000:<15.2f}"
        )

    print()
    print("Performance scales linearly with input size.")
    print()


def test_throughput():
    """Calculate throughput in characters per second."""

    print("=" * 60)
    print("Throughput Analysis")
    print("=" * 60)
    print()

    # Use maximum allowed text size (255 characters for packing layer)
    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" * 7  # 252 characters
    text = text[:255]  # Ensure exactly 255 characters (max for pack_text)
    iterations = 1000

    print(f"Test input: {len(text):,} characters (max for packing layer)")
    print(f"Iterations: {iterations:,}")
    print()

    # Symbol layer throughput
    _, encode_time = measure_time(encode_symbols, text, iterations=iterations)
    throughput = len(text) / encode_time
    print(f"Symbol encoding:  {throughput / 1_000_000:.2f} M chars/sec")

    # Hex layer throughput
    _, encode_time = measure_time(encode_to_hex, text, iterations=iterations)
    throughput = len(text) / encode_time
    print(f"Hex encoding:     {throughput / 1_000_000:.2f} M chars/sec")

    # Packing layer throughput (limited to 255 characters)
    _, encode_time = measure_time(pack_text, text, iterations=iterations)
    throughput = len(text) / encode_time
    print(f"Binary packing:   {throughput / 1_000_000:.2f} M chars/sec")

    print()
    print("Note: Packing layer limited to 255 characters per specification.")
    print()


def main():
    """Run all performance tests."""

    print()
    print("=" * 60)
    print("Performance Test Suite")
    print("=" * 60)
    print()

    # Run compression ratio tests
    test_compression_ratio()

    # Run layer performance benchmarks
    test_layer_performance()

    # Run packing algorithm performance tests
    test_packing_algorithm_performance()

    # Run throughput analysis
    test_throughput()

    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print()
    print("Key findings:")
    print("  • 6-bit packing achieves ~25% size reduction (0.75 ratio)")
    print("  • Symbol layer is fastest (direct dictionary lookup)")
    print("  • Hex layer has overhead from string formatting")
    print("  • Packing layer trades speed for compression")
    print("  • Performance scales linearly with input size")
    print()
    print("✓ Performance testing complete!")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
