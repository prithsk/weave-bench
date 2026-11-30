import io
from budgetkit import cli

CSV = "id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,A,1500,food\n2,2026-03-05T09:15:00-06:00,B,2500,transit\n"


def test_overspent_shows_zero_and_amount_over(tmp_path):
    f = tmp_path / "t.csv"; f.write_text(CSV)
    out = io.StringIO()
    cli.main([str(f)], out, budgets={"food": 1000, "transit": 3000})
    text = out.getvalue()
    assert "food: $15.00 (remaining $0.00, over by $5.00)" in text
    assert "transit: $25.00 (remaining $5.00)" in text
