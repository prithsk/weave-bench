from budgetkit.parse import parse_csv

def test_example_quoted_comma():
    rows = parse_csv('id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,"Coffee, large",450,food\n')
    assert rows[0]["desc"] == "Coffee, large" and rows[0]["amount_cents"] == 450
