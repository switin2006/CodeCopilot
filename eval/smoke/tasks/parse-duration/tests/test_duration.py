import pytest

from duration import parse_duration


@pytest.mark.parametrize("text, expected", [
    ("45s", 45),
    ("2h", 7200),
    ("1h30m", 5400),
    ("1h 30m", 5400),
    ("2d", 172800),
    ("1d2h3m4s", 93784),
    ("1d 2h 3m 4s", 93784),
    ("0s", 0),
    ("90m", 5400),
    ("  10m  ", 600),
])
def test_valid(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize("text", [
    "", "   ", "banana", "5", "1x", "1h 30x", "1h2h", "30m1h", "1s1d", "h", "1.5h", "-1h", "1h,30m",
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
