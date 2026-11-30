def format_cents(cents):
    """Format integer cents as dollars, for example 12345 -> "$123.45"."""
    dollars = cents // 100
    rem = cents % 100
    return f"${dollars}.{rem:02d}"


def round_cents(x):
    """Round a fractional number of cents to whole cents."""
    return int(x + 0.5)
