"""Base62 encoder/decoder with shuffled alphabet for short code generation."""

# Shuffled Base62 alphabet to reduce guessability of sequential codes
ALPHABET = "k3bMwQ8XvNfR7TsYjL2gUhHpZ6cV5DA9rtKSxJnIF4emGCyPzauOWBdEq1i0ol"
BASE = len(ALPHABET)


def encode(num: int) -> str:
    """Encode a non-negative integer to a Base62 string."""
    if num < 0:
        raise ValueError("Cannot encode negative numbers")
    if num == 0:
        return ALPHABET[0]
    chars = []
    while num > 0:
        chars.append(ALPHABET[num % BASE])
        num //= BASE
    return "".join(reversed(chars))


def decode(code: str) -> int:
    """Decode a Base62 string back to an integer."""
    if not code:
        raise ValueError("Cannot decode empty string")
    num = 0
    for char in code:
        idx = ALPHABET.index(char)
        num = num * BASE + idx
    return num
