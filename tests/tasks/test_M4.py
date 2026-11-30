import pytest
from budgetkit.convert import convert

RATES = {"USD": 1.0, "EUR": 1.10, "JPY": 0.0067}


def test_convert():
    assert convert(1000, "EUR", "USD", RATES) == 1100
    assert convert(1100, "USD", "EUR", RATES) == 1000
    assert convert(100000, "JPY", "USD", RATES) == 670


def test_half_even():
    assert convert(5, "USD", "USD", {"USD": 1.0}) == 5
    assert convert(1, "EUR", "USD", {"USD": 1.0, "EUR": 2.5}) == 2
    assert convert(1, "EUR", "USD", {"USD": 1.0, "EUR": 3.5}) == 4


def test_unknown_currency():
    with pytest.raises(ValueError):
        convert(100, "GBP", "USD", RATES)
