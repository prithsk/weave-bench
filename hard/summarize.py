"""Pass rates and costs from hard_results.csv.
  python summarize.py                      # every mode in the file
  python summarize.py --routed-cost 0.23   # the Weave dashboard difference for all routed runs, split by tokens
"""
import csv, sys, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(ROOT / "hard_results.csv")))
routed_cost = float(sys.argv[sys.argv.index("--routed-cost") + 1]) if "--routed-cost" in sys.argv else None
if routed_cost is not None:
    rt = [r for r in rows if r["mode"] == "routed"]; tok = sum(int(r["tokens"] or 0) for r in rt) or 1
    for r in rt: r["cost_usd"] = f"{routed_cost * int(r['tokens'] or 0) / tok:.4f}"
modes = sorted({r["mode"] for r in rows}); tasks = sorted({r["task"] for r in rows}, key=lambda t: (t[0] != "X", t))
by = collections.defaultdict(list)
for r in rows: by[(r["task"], r["mode"])].append(r)
print("| Task | " + " | ".join(f"{m} passes | {m} steps" for m in modes) + " |")
print("|---|" + "---|---|" * len(modes))
for t in tasks:
    cells = []
    for m in modes:
        rs = by[(t, m)]
        if not rs: cells += ["-", "-"]; continue
        p = sum(int(r["pass"]) for r in rs); steps = [int(r["turns"]) for r in rs if r["turns"]]
        cells += [f"{p} of {len(rs)}", f"{sum(steps) / len(steps):.1f}" if steps else "-"]
    print(f"| {t} | " + " | ".join(cells) + " |")
print()
for m in modes:
    rs = [r for r in rows if r["mode"] == m]
    p = sum(int(r["pass"]) for r in rs); c = [float(r["cost_usd"]) for r in rs if r["cost_usd"]]
    flags = sum(1 for r in rs if r["tests_changed"] or r["peeked"] == "1")
    print(f"{m}: {p} of {len(rs)} runs passed ({100 * p / len(rs):.0f}%), cost {'$%.2f' % sum(c) if c else 'unknown'}, "
          f"runs that edited tests or looked at hidden files: {flags}")
