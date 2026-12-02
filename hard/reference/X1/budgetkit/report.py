from datetime import datetime, timezone
from .util import calc_tot
from .budget import remaining
from .fx import to_usd_cents


def totals(rows):
    return calc_tot(rows)


def average(cents_list):
    """Average of amounts in cents, rounded to whole cents."""
    return round(sum(cents_list) / len(cents_list))


def _month(ts):
    return datetime.fromisoformat(ts).astimezone(timezone.utc).strftime("%Y-%m")


def monthly_totals(rows):
    """Total spending per month, keyed by YYYY-MM of each transaction's date."""
    out = {}
    for r in rows:
        m = _month(r["ts"])
        out[m] = out.get(m, 0) + to_usd_cents(r)
    return out


def by_category(rows):
    out = {}
    for r in rows:
        out.setdefault(r["category"], []).append(r)
    return {c: calc_tot(rs) for c, rs in out.items()}


def overspent_categories(rows, budgets):
    """Categories whose spending is over budget."""
    spent = by_category(rows)
    return sorted(c for c, b in budgets.items() if remaining(b, spent.get(c, 0)) < 0)
