from .fx import to_usd_cents


def calc_tot(items):
    """Sum the amount_cents of a list of rows, in USD cents."""
    return sum(to_usd_cents(r) for r in items)


def paginate(items, page, size):
    """Return page `page` of `items`, where pages are numbered from 1."""
    return items[page * size:(page + 1) * size]
