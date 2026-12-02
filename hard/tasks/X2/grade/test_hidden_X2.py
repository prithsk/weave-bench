import copy
from budgetkit.recur import expand_recurring
from budgetkit.report import monthly_totals

def sub(rid, ts, desc="Stream (monthly)", amount=1599, cat="fun"):
    return {"id": rid, "ts": ts, "desc": desc, "amount_cents": amount, "category": cat}

def test_end_of_month_clamps_from_original_day():
    out = expand_recurring([sub("1", "2026-01-31T09:30:00-06:00")], "2026-04")
    assert [r["ts"] for r in out] == ["2026-01-31T09:30:00-06:00", "2026-02-28T09:30:00-06:00",
                                      "2026-03-31T09:30:00-06:00", "2026-04-30T09:30:00-06:00"]

def test_leap_year_february():
    out = expand_recurring([sub("1", "2028-01-30T12:00:00+05:30")], "2028-03")
    assert [r["ts"] for r in out] == ["2028-01-30T12:00:00+05:30", "2028-02-29T12:00:00+05:30", "2028-03-30T12:00:00+05:30"]

def test_year_rollover_and_ids():
    out = expand_recurring([sub("9", "2026-11-15T00:05:00-08:00")], "2027-02")
    assert [r["id"] for r in out] == ["9", "9-2026-12", "9-2027-01", "9-2027-02"]
    assert out[-1]["ts"] == "2027-02-15T00:05:00-08:00"

def test_copies_keep_fields():
    out = expand_recurring([sub("3", "2026-05-02T10:00:00-05:00", desc="Phone (monthly)", amount=4500, cat="bills")], "2026-06")
    assert {k: out[1][k] for k in ("desc", "amount_cents", "category")} == {"desc": "Phone (monthly)", "amount_cents": 4500, "category": "bills"}

def test_non_subscription_and_future_rows_untouched():
    rows = [sub("1", "2026-03-01T12:00:00-06:00", desc="Groceries"),
            sub("2", "2026-06-01T12:00:00-06:00"),
            sub("3", "2026-03-05T12:00:00-06:00", desc="monthly report")]
    out = expand_recurring(rows, "2026-05")
    assert [r["id"] for r in out] == ["1", "3", "2"]

def test_until_same_month_adds_nothing():
    out = expand_recurring([sub("1", "2026-03-10T12:00:00-06:00")], "2026-03")
    assert [r["id"] for r in out] == ["1"]

def test_sorted_and_stable():
    rows = [sub("a", "2026-01-20T12:00:00-06:00"), {"id": "b", "ts": "2026-02-05T12:00:00-06:00", "desc": "Rent", "amount_cents": 1, "category": "home"},
            {"id": "c", "ts": "2026-02-20T12:00:00-06:00", "desc": "Tie", "amount_cents": 1, "category": "x"}]
    out = expand_recurring(rows, "2026-02")
    assert [r["id"] for r in out] == ["a", "b", "c", "a-2026-02"]

def test_inputs_not_changed():
    rows = [sub("1", "2026-01-31T09:30:00-06:00")]
    before = copy.deepcopy(rows)
    out = expand_recurring(rows, "2026-03")
    assert rows == before and out is not rows and len(rows) == 1

def test_monthly_totals_count_copies():
    out = expand_recurring([sub("1", "2026-01-15T12:00:00-06:00", amount=1000)], "2026-03")
    assert monthly_totals(out) == {"2026-01": 1000, "2026-02": 1000, "2026-03": 1000}
