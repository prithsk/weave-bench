from budgetkit.parse import parse_csv


def test_quoted_commas():
    text = 'id,ts,desc,amount_cents,category\n7,2026-03-04T12:00:00-06:00,"Coffee, large",450,food\n'
    rows = parse_csv(text)
    assert rows[0]["desc"] == "Coffee, large" and rows[0]["amount_cents"] == 450 and rows[0]["category"] == "food"
