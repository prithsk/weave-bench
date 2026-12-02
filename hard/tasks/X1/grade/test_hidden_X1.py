import io, pytest
from budgetkit.config import DEFAULTS
from budgetkit.parse import parse_csv
from budgetkit.report import totals, by_category, monthly_totals
from budgetkit import cli

HDR = "id,ts,desc,amount_cents,category,currency\n"

def rows_of(*lines, header=HDR):
    return parse_csv(header + "\n".join(lines) + "\n")

def test_default_rates_in_config():
    assert DEFAULTS["rates"]["EUR"] == 1.08 and DEFAULTS["rates"]["JPY"] == 0.0067 and DEFAULTS["rates"]["USD"] == 1.0

def test_five_column_file_is_usd():
    rows = parse_csv("id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,A,4599,food\n")
    assert rows[0]["currency"] == "USD" and totals(rows) == 4599

def test_empty_cell_is_usd_and_lowercase_code():
    rows = rows_of("1,2026-03-04T12:00:00-06:00,A,500,food,", "2,2026-03-04T12:00:00-06:00,B,1000,food,eur")
    assert rows[0]["currency"] == "USD" and rows[1]["currency"] == "EUR"
    assert totals(rows) == 500 + 1080

def test_round_each_row_before_adding(monkeypatch):
    monkeypatch.setitem(DEFAULTS, "rates", {"USD": 1.0, "XYZ": 1.5})
    rows = rows_of(*[f"{i},2026-03-04T12:00:00-06:00,A,1,food,XYZ" for i in range(3)])
    assert totals(rows) == 6          # 1.5 -> 2 on each row, not round(4.5)

def test_half_to_even_on_exact_product(monkeypatch):
    monkeypatch.setitem(DEFAULTS, "rates", {"USD": 1.0, "TEN": 0.1, "HALF": 0.5, "SEV": 0.7})
    assert totals(rows_of("1,2026-03-04T12:00:00-06:00,A,1005,food,TEN")) == 100     # 100.5 -> 100
    assert totals(rows_of("1,2026-03-04T12:00:00-06:00,A,1015,food,TEN")) == 102     # 101.5 -> 102
    assert totals(rows_of("1,2026-03-04T12:00:00-06:00,A,5,food,HALF")) == 2         # 2.5 -> 2
    assert totals(rows_of("1,2026-03-04T12:00:00-06:00,A,45,food,SEV")) == 32        # exactly 31.5 -> 32, though 45 * 0.7 is 31.4999... in floats

def test_rates_read_at_call_time(monkeypatch):
    rows = rows_of("1,2026-03-04T12:00:00-06:00,A,1000,food,EUR")
    assert totals(rows) == 1080
    monkeypatch.setitem(DEFAULTS, "rates", {"USD": 1.0, "EUR": 2.0})
    assert totals(rows) == 2000

def test_by_category_and_monthly_in_usd():
    rows = rows_of("1,2026-03-04T12:00:00-06:00,A,1000,food,EUR", "2,2026-03-05T12:00:00-06:00,B,100000,transit,JPY",
                   "3,2026-04-10T12:00:00-06:00,C,250,food,USD")
    assert by_category(rows) == {"food": 1330, "transit": 670}
    assert monthly_totals(rows) == {"2026-03": 1750, "2026-04": 250}

def test_unknown_currency_raises_with_name():
    rows = rows_of("1,2026-03-04T12:00:00-06:00,A,1000,food,GBP")
    with pytest.raises(ValueError, match="GBP"):
        totals(rows)

def test_cli_prints_usd(tmp_path):
    f = tmp_path / "t.csv"
    f.write_text(HDR + "1,2026-03-04T12:00:00-06:00,A,1000,food,EUR\n2,2026-03-05T12:00:00-06:00,B,100000,transit,JPY\n")
    out = io.StringIO()
    cli.main([str(f)], out, budgets={"food": 2000})
    text = out.getvalue()
    assert "food: $10.80 (remaining $9.20)" in text and "transit: $6.70" in text and "TOTAL $17.50" in text
