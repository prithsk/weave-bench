import calendar
from datetime import datetime

def expand_recurring(rows, until):
    uy, um = map(int, until.split("-"))
    originals = [dict(r) for r in rows]; copies = []
    for r in rows:
        if not r["desc"].endswith(" (monthly)"):
            continue
        t = datetime.fromisoformat(r["ts"]); y, m = t.year, t.month
        while True:
            m += 1
            if m == 13: y, m = y + 1, 1
            if (y, m) > (uy, um): break
            day = min(t.day, calendar.monthrange(y, m)[1])
            c = dict(r); c["id"] = f"{r['id']}-{y:04d}-{m:02d}"; c["ts"] = t.replace(year=y, month=m, day=day).isoformat()
            copies.append(c)
    allr = [(0, i, x) for i, x in enumerate(originals)] + [(1, i, x) for i, x in enumerate(copies)]
    allr.sort(key=lambda z: (datetime.fromisoformat(z[2]["ts"]), z[0], z[1]))
    return [z[2] for z in allr]
