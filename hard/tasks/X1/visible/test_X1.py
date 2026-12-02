from budgetkit.parse import parse_csv
from budgetkit.report import totals

def test_example_one_eur_row():
    rows = parse_csv("id,ts,desc,amount_cents,category,currency\n1,2026-03-04T12:00:00-06:00,Cafe,1000,food,EUR\n")
    assert rows[0]["currency"] == "EUR" and rows[0]["amount_cents"] == 1000
    assert totals(rows) == 1080
