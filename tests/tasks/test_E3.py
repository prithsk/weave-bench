from budgetkit.budget import with_tax


def test_tax_from_config():
    assert with_tax(2000) == 2165
    assert with_tax(2000, {"tax_rate": 0.10}) == 2200
