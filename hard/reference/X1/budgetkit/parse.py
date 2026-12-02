from datetime import datetime, timezone


def parse_csv(text):
    """Parse rows of id,timestamp,description,amount_cents,category[,currency]. The first line is a header."""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    rows = []
    for line in lines[1:]:
        parts = line.split(",")
        rid, ts, desc, amount, cat = parts[:5]
        cur = (parts[5].strip() if len(parts) > 5 else "") or "USD"
        rows.append({"id": rid, "ts": ts, "desc": desc, "amount_cents": int(amount), "category": cat, "currency": cur.upper()})
    return rows


def parse_date(ts):
    """Return the calendar date of an ISO timestamp such as 2026-01-31T23:30:00-06:00."""
    return datetime.fromisoformat(ts).astimezone(timezone.utc).date()
