import re

_MULTIPLIERS = (86400, 3600, 60, 1)
_PATTERN = re.compile(r"\s*(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?\s*")


def parse_duration(text):
    """Parse strings like '1h30m', '45s' or '2d 4h' into a number of seconds."""
    match = _PATTERN.fullmatch(text)
    if not match or all(part is None for part in match.groups()):
        raise ValueError(f"invalid duration: {text!r}")
    return sum(int(part) * mult for part, mult in zip(match.groups(), _MULTIPLIERS) if part is not None)
