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
