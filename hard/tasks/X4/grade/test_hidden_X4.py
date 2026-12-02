import io
from budgetkit.budget import budget_report
from budgetkit.parse import parse_csv
from budgetkit import cli

H = "id,ts,desc,amount_cents,category\n"

def rows(*lines):
    return parse_csv(H + "\n".join(lines) + "\n")

def test_rollover_from_previous_month():
    r = rows("1,2026-02-10T12:00:00-06:00,A,2000,food", "2,2026-03-10T12:00:00-06:00,B,7000,food")
    assert budget_report(r, {"food": 5000}, "2026-03")["food"] == {"spent": 7000, "limit": 8000, "remaining": 1000, "over": 0}

def test_overspent_previous_month_rolls_nothing():
    r = rows("1,2026-02-10T12:00:00-06:00,A,9000,food", "2,2026-03-10T12:00:00-06:00,B,6000,food")
    assert budget_report(r, {"food": 5000}, "2026-03")["food"] == {"spent": 6000, "limit": 5000, "remaining": 0, "over": 1000}

def test_only_one_month_back():
    r = rows("1,2026-03-10T12:00:00-06:00,B,1000,food")    # nothing in Feb, Jan unused too
    assert budget_report(r, {"food": 5000}, "2026-03")["food"]["limit"] == 10000

def test_january_takes_december():
    r = rows("1,2025-12-10T12:00:00-06:00,A,1000,food", "2,2026-01-10T12:00:00-06:00,B,100,food")
    assert budget_report(r, {"food": 3000}, "2026-01")["food"] == {"spent": 100, "limit": 5000, "remaining": 4900, "over": 0}

def test_local_date_near_midnight():
    r = rows("1,2026-03-31T23:30:00-06:00,Late,1500,food", "2,2026-04-01T00:30:00+02:00,Early,700,food")
    rep = budget_report(r, {"food": 5000}, "2026-03")
    assert rep["food"]["spent"] == 1500
    assert budget_report(r, {"food": 5000}, "2026-04")["food"]["spent"] == 700

def test_every_budgeted_category_and_others_ignored():
    r = rows("1,2026-03-10T12:00:00-06:00,A,1000,transit", "2,2026-04-10T12:00:00-06:00,B,999,food")
    rep = budget_report(r, {"food": 2000, "fun": 500}, "2026-03")
    assert set(rep) == {"food", "fun"}
    assert rep["food"]["spent"] == 0 and rep["fun"] == {"spent": 0, "limit": 1000, "remaining": 1000, "over": 0}

def test_cli_month(tmp_path):
    f = tmp_path / "t.csv"
    f.write_text(H + "1,2026-02-10T12:00:00-06:00,A,2000,food\n2,2026-03-10T12:00:00-06:00,B,7000,food\n"
                 "3,2026-03-11T12:00:00-06:00,C,2500,transit\n4,2026-03-12T12:00:00-06:00,D,1200,books\n")
    out = io.StringIO()
    cli.main([str(f), "--month", "2026-03"], out, budgets={"transit": 2000, "food": 5000})
    lines = [l for l in out.getvalue().splitlines() if l.strip()]
    assert lines == ["food: spent $70.00 of $80.00, remaining $10.00",
                     "transit: spent $25.00 of $40.00, remaining $15.00",
                     "TOTAL spent $107.00"]

def test_cli_month_over(tmp_path):
    f = tmp_path / "t.csv"
    f.write_text(H + "1,2026-03-10T12:00:00-06:00,B,7000,food\n")
    out = io.StringIO()
    cli.main([str(f), "--month", "2026-03"], out, budgets={"food": 3000})
    assert "food: spent $70.00 of $60.00, over by $10.00" in out.getvalue()
