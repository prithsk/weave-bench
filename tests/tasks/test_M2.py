import io, json
from budgetkit import cli

CSV = "id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,A,4599,food\n2,2026-03-05T09:15:00-06:00,B,2500,transit\n"


def test_json_flag(tmp_path):
    f = tmp_path / "t.csv"; f.write_text(CSV)
    out = io.StringIO()
    assert cli.main([str(f), "--json"], out) == 0
    data = json.loads(out.getvalue())
    assert data == {"total_cents": 7099, "count": 2, "by_category": {"food": 4599, "transit": 2500}}
