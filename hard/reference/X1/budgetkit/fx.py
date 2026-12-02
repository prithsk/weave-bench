from decimal import Decimal, ROUND_HALF_EVEN
from .config import DEFAULTS

def to_usd_cents(row):
    cur = row.get("currency", "USD").upper()
    rates = DEFAULTS["rates"]
    if cur not in rates:
        raise ValueError(f"unknown currency {cur}")
    return int((Decimal(row["amount_cents"]) * Decimal(str(rates[cur]))).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
