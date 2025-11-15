"""Symbol mapping layer for 6-bit encoding system.

This module implements the bijective mapping between the 40-symbol alphabet
and integer values [0, 39]. It provides the foundation for all other encoding
layers in the pipeline.

Alphabet: 0-9, A-Z, [, ], space, !
Grid Organization: 4 rows × 10 columns
"""


# Forward mapping: character → integer [0, 39]
CHAR_TO_INT: dict[str, int] = {}

# Reverse mapping: integer [0, 39] → character
INT_TO_CHAR: dict[int, str] = {}

# Build mappings from specification
# Row 0: Digits with wrap (1→1, 2→2, ..., 9→9, 0→0)
# Row 1: Letters A-J
# Row 2: Letters K-T
# Row 3: Letters U-Z, [, ], space, !
rows = [
    ("1234567890", 0),  # Row 0: 1-0 with wrap
    ("ABCDEFGHIJ", 1),  # Row 1: A-J
    ("KLMNOPQRST", 2),  # Row 2: K-T
    ("UVWXYZ[] !", 3),  # Row 3: U-Z + symbols
]

for chars, row_index in rows:
    for col_index, char in enumerate(chars):
        # Calculate integer value based on row and column
        if row_index == 0:
            # Row 0 has special numbering: 1→1, 2→2, ..., 9→9, 0→0
            if char == "0":
                int_value = 0
            else:
                int_value = col_index + 1
        else:
            int_value = row_index * 10 + col_index

        CHAR_TO_INT[char] = int_value
        INT_TO_CHAR[int_value] = char


def char_to_int(char: str) -> int:
    """Convert single character to integer (0-39).

    Args:
        char: Single character from the 40-symbol alphabet

    Returns:
        Integer value [0, 39]. Unknown characters map to 38 (space)
    """
    return CHAR_TO_INT.get(char, 38)


def int_to_char(value: int) -> str:
    """Convert integer (0-39) to character.

    Args:
        value: Integer in range [0, 39]

    Returns:
        Corresponding character from the alphabet

    Raises:
        KeyError: If value is outside valid range [0, 39]
    """
    return INT_TO_CHAR[value]


def encode_symbols(text: str) -> list[int]:
    """Convert text to list of integers.

    Args:
        text: String containing characters from the 40-symbol alphabet

    Returns:
        List of integers [0, 39], one per character.
        Unknown characters map to 38 (space)
    """
    return [char_to_int(char) for char in text]


def decode_symbols(values: list[int]) -> str:
    """Convert list of integers to text.

    Args:
        values: List of integers in range [0, 39]

    Returns:
        Decoded text string

    Raises:
        KeyError: If any value is outside valid range [0, 39]
    """
    return "".join(int_to_char(value) for value in values)


def validate_mapping() -> None:
    """Validate mapping consistency and specification compliance.

    Verifies:
    1. Bijection property: forward and reverse mappings are inverses
    2. 4×10 grid specification compliance
    3. All 40 characters map to distinct integers [0, 39]
    4. All integers [0, 39] map to distinct characters

    Raises:
        ValueError: If any validation check fails
    """
    # Expected mappings per specification (4×10 grid)
    expected_mappings = {
        # Row 0: Digits with wrap (1→1, 2→2, ..., 9→9, 0→0)
        "1": 1,
        "2": 2,
        "3": 3,
        "4": 4,
        "5": 5,
        "6": 6,
        "7": 7,
        "8": 8,
        "9": 9,
        "0": 0,
        # Row 1: A-J (10-19)
        "A": 10,
        "B": 11,
        "C": 12,
        "D": 13,
        "E": 14,
        "F": 15,
        "G": 16,
        "H": 17,
        "I": 18,
        "J": 19,
        # Row 2: K-T (20-29)
        "K": 20,
        "L": 21,
        "M": 22,
        "N": 23,
        "O": 24,
        "P": 25,
        "Q": 26,
        "R": 27,
        "S": 28,
        "T": 29,
        # Row 3: U-Z, [, ], space, ! (30-39)
        "U": 30,
        "V": 31,
        "W": 32,
        "X": 33,
        "Y": 34,
        "Z": 35,
        "[": 36,
        "]": 37,
        " ": 38,
        "!": 39,
    }

    # Verify specification compliance
    for char, expected_int in expected_mappings.items():
        actual_int = CHAR_TO_INT.get(char)
        if actual_int != expected_int:
            raise ValueError(
                f"Mapping mismatch for '{char}': expected {expected_int}, got {actual_int}"
            )

    # Verify bijection property: forward then reverse should give identity
    for char, int_value in CHAR_TO_INT.items():
        if INT_TO_CHAR.get(int_value) != char:
            raise ValueError(
                f"Bijection violation: char '{char}' → {int_value} → '{INT_TO_CHAR.get(int_value)}'"
            )

    # Verify reverse bijection: reverse then forward should give identity
    for int_value, char in INT_TO_CHAR.items():
        if CHAR_TO_INT.get(char) != int_value:
            raise ValueError(
                f"Bijection violation: {int_value} → '{char}' → {CHAR_TO_INT.get(char)}"
            )

    # Verify exactly 40 mappings
    if len(CHAR_TO_INT) != 40:
        raise ValueError(f"Expected 40 character mappings, got {len(CHAR_TO_INT)}")

    if len(INT_TO_CHAR) != 40:
        raise ValueError(f"Expected 40 integer mappings, got {len(INT_TO_CHAR)}")

    # Verify all integers in range [0, 39]
    for int_value in INT_TO_CHAR.keys():
        if not (0 <= int_value <= 39):
            raise ValueError(f"Integer {int_value} outside valid range [0, 39]")


# Execute validation on module import
validate_mapping()
