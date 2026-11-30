from datetime import date
from budgetkit.parse import parse_csv
from budgetkit.store import Store
from budgetkit.report import monthly_totals

CSV = """id,ts,desc,amount_cents,category
1,2026-01-31T23:30:00-06:00,Late snack,800,food
2,2026-02-01T00:30:00+09:00,Early ramen,1200,food
"""


def test_month_uses_local_date_as_written():
    assert monthly_totals(parse_csv(CSV)) == {"2026-01": 800, "2026-02": 1200}


def test_rows_on_local_date():
    s = Store().load(parse_csv(CSV))
    assert [r["id"] for r in s.rows_on(date(2026, 1, 31))] == ["1"]
    assert [r["id"] for r in s.rows_on(date(2026, 2, 1))] == ["2"]
