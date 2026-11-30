import sys
from .parse import parse_csv
from .report import by_category
from .budget import remaining
from .money import format_cents
from .util import calc_tot


def main(argv, out=sys.stdout, budgets=None):
    """budgetkit FILE: print spending per category, remaining budget and the total."""
    text = open(argv[0]).read()
    rows = parse_csv(text)
    budgets = budgets or {}
    for cat, spent in sorted(by_category(rows).items()):
        line = f"{cat}: {format_cents(spent)}"
        if cat in budgets:
            line += f" (remaining {format_cents(remaining(budgets[cat], spent))})"
        print(line, file=out)
    print(f"TOTAL {format_cents(calc_tot(rows))}", file=out)
    return 0
