from budgetkit.recur import expand_recurring

def test_example_two_more_months():
    rows = [{"id": "7", "ts": "2026-02-10T08:00:00-06:00", "desc": "Gym (monthly)", "amount_cents": 3000, "category": "health"}]
    out = expand_recurring(rows, "2026-04")
    assert [r["id"] for r in out] == ["7", "7-2026-03", "7-2026-04"]
    assert out[2]["ts"] == "2026-04-10T08:00:00-06:00"
