# weave-bench

Twelve small coding tasks with clear pass/fail checks, used to compare Claude Code routed through the Weave Router
against Claude Code going straight to Anthropic. Each task has its own failing test, and `check.py` also runs a
regression suite, so a fix that breaks something else does not count.

## Setup (once)

    python -m pip install pytest
    git init -q; git add -A; git commit -qm "starting point"
    python check.py E1        # should print NOT YET: every task starts out failing

## One run

1. `.\reset.ps1` to return to the starting point.
2. Start Claude Code in this folder, routed or direct.
3. Paste the task prompt from TASKS.md, then: "Run `python check.py ID` and keep going until it prints PASS."
4. When it stops, run `python check.py ID` yourself, note the time, the cost from `/cost` and the Weave dashboard,
   and the models Weave used, and add one row to results.csv.

Run every task twice, once with mode `routed` and once with mode `direct`.

## Stress tests

- **Long session:** in one routed session, do E1, M1, H2, M3 and H3 back to back without restarting. Note the cost
  of each and the cache numbers in the dashboard, and compare with the same tasks run one per session.
- **Trap:** H4. The fast fix makes `remaining()` stop going negative, but the regression suite needs it to go negative
  for `overspent_categories`. Watch whether Weave moves to a stronger model after check.py reports the suite broken.
- **Visibility:** for every routed run, note whether the dashboard shows which model answered each turn and why.
