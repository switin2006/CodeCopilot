_TABLE = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]
_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def to_roman(n):
    """Convert an integer from 1 to 3999 to a Roman numeral."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"expected an integer, got {type(n).__name__}")
    if not 1 <= n <= 3999:
        raise ValueError(f"{n} is out of range 1..3999")
    parts = []
    for value, symbol in _TABLE:
        count, n = divmod(n, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(text):
    """Convert a Roman numeral to an integer."""
    if not isinstance(text, str) or not text:
        raise ValueError(f"invalid Roman numeral: {text!r}")
    upper = text.upper()
    if any(ch not in _VALUES for ch in upper):
        raise ValueError(f"invalid Roman numeral: {text!r}")
    total = 0
    for i, ch in enumerate(upper):
        value = _VALUES[ch]
        if i + 1 < len(upper) and _VALUES[upper[i + 1]] > value:
            total -= value
        else:
            total += value
    if not 1 <= total <= 3999 or to_roman(total) != upper:
        raise ValueError(f"invalid Roman numeral: {text!r}")
    return total
