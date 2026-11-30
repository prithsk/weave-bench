from budgetkit import util, report, cli
from budgetkit.parse import parse_csv


def test_renamed():
    assert hasattr(util, "calculate_total") and not hasattr(util, "calc_tot")
    rows = [{"amount_cents": 5}, {"amount_cents": 7}]
    assert util.calculate_total(rows) == 12


def test_no_old_name_anywhere():
    import pathlib
    root = pathlib.Path(util.__file__).parent
    assert not any("calc_tot" in p.read_text() for p in root.glob("*.py"))
