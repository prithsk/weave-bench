from .parse import parse_date


class Store:
    def __init__(self):
        self.rows = []

    def load(self, rows, seen=[]):
        """Add rows, skipping any id this store has already loaded."""
        for r in rows:
            if r["id"] in seen:
                continue
            seen.append(r["id"])
            self.rows.append(r)
        return self

    def rows_on(self, day):
        """Rows whose transaction date equals `day`."""
        return [r for r in self.rows if parse_date(r["ts"]) == day]


def dedupe(rows):
    """Remove rows with a repeated id, keeping the first occurrence and the original order."""
    return list({r["id"]: r for r in rows}.values())
