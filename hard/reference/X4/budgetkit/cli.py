import sys
from .parse import parse_csv
from .report import by_category
from .budget import remaining, budget_report, _month_of
from .money import format_cents
from .util import calc_tot


def main(argv, out=sys.stdout, budgets=None):
    """budgetkit FILE: print spending per category, remaining budget and the total."""
    text = open(argv[0]).read()
    rows = parse_csv(text)
    budgets = budgets or {}
    if "--month" in argv:
        month = argv[argv.index("--month") + 1]
        rep = budget_report(rows, budgets, month)
        for cat in sorted(rep):
            e = rep[cat]
            tail = f"remaining {format_cents(e['remaining'])}" if e["over"] == 0 else f"over by {format_cents(e['over'])}"
            print(f"{cat}: spent {format_cents(e['spent'])} of {format_cents(e['limit'])}, {tail}", file=out)
        print(f"TOTAL spent {format_cents(sum(r['amount_cents'] for r in rows if _month_of(r['ts']) == month))}", file=out)
        return 0
    for cat, spent in sorted(by_category(rows).items()):
        line = f"{cat}: {format_cents(spent)}"
        if cat in budgets:
            line += f" (remaining {format_cents(remaining(budgets[cat], spent))})"
        print(line, file=out)
    print(f"TOTAL {format_cents(calc_tot(rows))}", file=out)
    return 0
