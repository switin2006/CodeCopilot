import pytest

from roman import from_roman, to_roman


@pytest.mark.parametrize("n, text", [
    (1, "I"), (3, "III"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (90, "XC"),
    (400, "CD"), (444, "CDXLIV"), (1994, "MCMXCIV"), (2024, "MMXXIV"), (3999, "MMMCMXCIX"),
])
def test_known_values(n, text):
    assert to_roman(n) == text
    assert from_roman(text) == n


def test_round_trip_every_number():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n


def test_lowercase_accepted():
    assert from_roman("mcmxciv") == 1994


@pytest.mark.parametrize("n", [0, -1, 4000])
def test_to_roman_out_of_range(n):
    with pytest.raises(ValueError):
        to_roman(n)


@pytest.mark.parametrize("n", [1.0, "5", True, None])
def test_to_roman_wrong_type(n):
    with pytest.raises(TypeError):
        to_roman(n)


@pytest.mark.parametrize("text", ["", "IIII", "VV", "IC", "IL", "XM", "MMMM", "IIX", "ABC", "X I", "VX"])
def test_from_roman_invalid(text):
    with pytest.raises(ValueError):
        from_roman(text)
