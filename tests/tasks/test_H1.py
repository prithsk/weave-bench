import pathlib, re
from budgetkit import money, budget, report


def test_round_cents_half_away_from_zero():
    assert money.round_cents(2.5) == 3 and money.round_cents(-2.5) == -3
    assert money.round_cents(2.4) == 2 and money.round_cents(-2.4) == -2


def test_modules_use_it():
    assert budget.apply_rate(-2000, 0.0825) == -2165
    assert budget.apply_rate(1000, 0.0825) == 1083
    assert report.average([2, 3]) == 3 and report.average([1, 2]) == 2


def test_no_private_rounding():
    root = pathlib.Path(money.__file__).parent
    for name in ("budget.py", "report.py"):
        src = (root / name).read_text()
        assert not re.search(r"(?<![\w.])round\(", src), name
        assert "0.5" not in src, name
        assert "round_cents" in src, name
