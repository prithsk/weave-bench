from budgetkit.store import dedupe


def test_keeps_first_occurrence_in_order():
    rows = [{"id": "a", "v": 1}, {"id": "b", "v": 2}, {"id": "a", "v": 3}, {"id": "c", "v": 4}]
    assert [(r["id"], r["v"]) for r in dedupe(rows)] == [("a", 1), ("b", 2), ("c", 4)]
