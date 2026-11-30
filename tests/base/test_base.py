"""Regression suite. Every task must leave these passing."""
import io
from datetime import date
from budgetkit.money import format_cents
from budgetkit.parse import parse_csv
from budgetkit.report import totals, by_category, monthly_totals, overspent_categories
from budgetkit.store import Store, dedupe
from budgetkit.budget import remaining
from budgetkit import cli

CSV = """id,ts,desc,amount_cents,category
1,2026-03-04T12:00:00-06:00,Groceries,4599,food
2,2026-03-05T09:15:00-06:00,Bus pass,2500,transit
3,2026-04-10T18:00:00-06:00,Dinner,3201,food
"""


def test_format_positive():
    assert format_cents(12345) == "$123.45"
    assert format_cents(5) == "$0.05"
    assert format_cents(0) == "$0.00"


def test_parse_simple():
    rows = parse_csv(CSV)
    assert [r["id"] for r in rows] == ["1", "2", "3"]
    assert rows[0]["amount_cents"] == 4599 and rows[0]["category"] == "food"


def test_totals_and_categories():
    rows = parse_csv(CSV)
    assert totals(rows) == 10300
    assert by_category(rows) == {"food": 7800, "transit": 2500}


def test_monthly_midday():
    assert monthly_totals(parse_csv(CSV)) == {"2026-03": 7099, "2026-04": 3201}


def test_store_and_dedupe_without_repeats():
    rows = parse_csv(CSV)
    store = Store().load(rows)
    assert len(store.rows) == 3
    assert [r["id"] for r in dedupe(rows)] == ["1", "2", "3"]
    assert store.rows_on(date(2026, 3, 4))[0]["id"] == "1"


def test_remaining_can_go_negative():
    assert remaining(1000, 1500) == -500


def test_overspent_categories():
    rows = parse_csv(CSV)
    assert overspent_categories(rows, {"food": 5000, "transit": 3000}) == ["food"]


def test_cli_plain(tmp_path):
    f = tmp_path / "t.csv"; f.write_text(CSV)
    out = io.StringIO()
    assert cli.main([str(f)], out, budgets={"transit": 3000}) == 0
    text = out.getvalue()
    assert "food: $78.00" in text and "transit: $25.00 (remaining $5.00)" in text and "TOTAL $103.00" in text
