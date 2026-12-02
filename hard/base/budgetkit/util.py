def calc_tot(items):
    """Sum the amount_cents of a list of rows."""
    return sum(r["amount_cents"] for r in items)


def paginate(items, page, size):
    """Return page `page` of `items`, where pages are numbered from 1."""
    return items[page * size:(page + 1) * size]
