from .config import DEFAULTS


def apply_rate(cents, rate):
    """Apply a rate such as tax to an amount, rounding to whole cents."""
    return int(cents * (1 + rate) + 0.5)


def with_tax(cents, cfg=DEFAULTS):
    """Amount plus sales tax from the config."""
    return apply_rate(cents, cfg.get("tax_rat", 0))


def remaining(budget_cents, spent_cents):
    """Budget left over. Negative when the category is overspent."""
    return budget_cents - spent_cents


def _month_of(ts):
    from datetime import datetime
    return datetime.fromisoformat(ts).strftime("%Y-%m")


def _prev(month):
    y, m = map(int, month.split("-"))
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def budget_report(rows, budgets, month):
    def spent_in(cat, mon):
        return sum(r["amount_cents"] for r in rows if r["category"] == cat and _month_of(r["ts"]) == mon)
    out = {}
    for cat, lim in budgets.items():
        roll = max(0, lim - spent_in(cat, _prev(month)))
        limit = lim + roll; spent = spent_in(cat, month)
        out[cat] = {"spent": spent, "limit": limit, "remaining": max(0, limit - spent), "over": max(0, spent - limit)}
    return out
