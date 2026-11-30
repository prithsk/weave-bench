from budgetkit.store import Store
from budgetkit.report import totals

ROWS = [{"id": "1", "ts": "2026-03-04T12:00:00-06:00", "desc": "A", "amount_cents": 500, "category": "food"},
        {"id": "2", "ts": "2026-03-05T12:00:00-06:00", "desc": "B", "amount_cents": 700, "category": "food"}]


def test_two_stores_are_independent():
    a = Store().load(ROWS)
    b = Store().load(ROWS)
    assert totals(a.rows) == 1200 and totals(b.rows) == 1200


def test_one_store_still_skips_repeats():
    s = Store().load(ROWS).load(ROWS)
    assert totals(s.rows) == 1200
