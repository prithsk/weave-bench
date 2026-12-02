import csv, io
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_EVEN


def parse_csv(text):
    """Parse bank-export CSV text into rows with id, ts, desc, amount_cents and category."""
    text = text.lstrip("﻿")
    lines = [l for l in text.splitlines() if l.strip()]
    reader = csv.reader(io.StringIO("\n".join(lines)), skipinitialspace=True)
    header = [h.strip().lower() for h in next(reader)]
    rows = []
    for rec in reader:
        d = {h: v.strip() for h, v in zip(header, rec)}
        if "amount_cents" in d:
            cents = int(d["amount_cents"])
        else:
            cents = int((Decimal(d["amount"]) * 100).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
        rows.append({"id": d["id"], "ts": d["ts"], "desc": d["desc"], "amount_cents": cents, "category": d["category"]})
    return rows


def parse_date(ts):
    """Return the calendar date of an ISO timestamp such as 2026-01-31T23:30:00-06:00."""
    return datetime.fromisoformat(ts).astimezone(timezone.utc).date()
