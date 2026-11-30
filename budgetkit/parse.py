from datetime import datetime, timezone


def parse_csv(text):
    """Parse rows of id,timestamp,description,amount_cents,category. The first line is a header."""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    rows = []
    for line in lines[1:]:
        rid, ts, desc, amount, cat = line.split(",")
        rows.append({"id": rid, "ts": ts, "desc": desc, "amount_cents": int(amount), "category": cat})
    return rows


def parse_date(ts):
    """Return the calendar date of an ISO timestamp such as 2026-01-31T23:30:00-06:00."""
    return datetime.fromisoformat(ts).astimezone(timezone.utc).date()
