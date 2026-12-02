from budgetkit.budget import budget_report
from budgetkit.parse import parse_csv

def test_example_one_month():
    rows = parse_csv("id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,Groceries,4599,food\n")
    assert budget_report(rows, {"food": 6000}, "2026-03")["food"] == {"spent": 4599, "limit": 12000, "remaining": 7401, "over": 0}   # nothing spent in February, so all 6000 rolls over
