from budgetkit.money import format_cents


def test_negative_amounts():
    assert format_cents(-5) == "-$0.05"
    assert format_cents(-12345) == "-$123.45"
    assert format_cents(12345) == "$123.45"
