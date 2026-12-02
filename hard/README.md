# weave-bench hard set

Eight harder tasks, graded with tests the agent never sees. Round one of weave-bench let the agent run its own grader
until it passed, so every model passed every task and the only signal was how many steps it took. This set fixes that.

- **Hidden grading.** The agent gets the task and, for the budgetkit tasks, one example test. After it stops,
  `grade.py` puts every test file back to its original version and adds hidden tests, so editing tests cannot help.
- **A step cap.** Each run gets at most 25 agent steps.
- **Repeats.** Each task runs 3 times in each mode, so results are pass rates.
- **Full records.** Each run saves its transcript, its code diff and its grade to `runs/`.

## The tasks

| ID | Source | What makes it hard |
|---|---|---|
| X1 | budgetkit | Multi-currency totals across four modules, with per-row rounding half to even on the exact product |
| X2 | budgetkit | Monthly subscription copies with end-of-month clamping, leap years, year rollover and stable sorting |
| X3 | budgetkit | A robust CSV parser with seven listed requirements, only one of which the example test covers |
| X4 | budgetkit | Monthly budgets with one-month rollover, local dates near midnight and a new CLI mode |
| R1 | humanize, real bug | `intword` fails to carry for values above about 10**22 |
| R2 | humanize, real bug | `naturalsize` shows 1000.0 kB in place of 1.0 MB at unit boundaries |
| R3 | humanize, real bug | `fractional` returns 2 1/1 and 0/1 |
| R4 | humanize, real bug | `naturaltime` and `precisedelta` overflow for far-future dates |

R1 to R4 come from real fixes in [python-humanize/humanize](https://github.com/python-humanize/humanize). Each task's
repo is the project at the commit just before the fix, and its hidden test is the test file from the fix commit.
`tasks/R*/task.json` records the fix commit. The only file I added to those snapshots is `src/humanize/_version.py`,
so the package imports without installing it.

## Checks on the grader

`python selftest.py` checks every task in both directions: the untouched code must fail the grader and the reference
fix in `reference/` must pass it. I also checked that typical wrong answers fail, for example float rounding in X1,
clamping from the last copy's day in X2 and UTC dates in X4.

## Run it

```powershell
python -m pip install pytest freezegun
python selftest.py                                   # must end with SELFTEST OK

# Trial: one run of each task with Opus, to drop any task Opus cannot do
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 direct
powershell -ExecutionPolicy Bypass -File .\run_hard.ps1 -Mode direct -Reps 1

# Full run
powershell -ExecutionPolicy Bypass -File .\run_hard.ps1 -Mode direct -Reps 2 -StartRep 2
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 routed
powershell -ExecutionPolicy Bypass -File .\run_hard.ps1 -Mode routed -Reps 3
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 restore

python summarize.py --routed-cost 0.00               # put in the Weave dashboard difference for the routed runs
```

## Files

| Path | What it holds |
|---|---|
| `tasks/<ID>/prompt.md` | The task as the agent sees it |
| `tasks/<ID>/grade/` | Hidden tests |
| `tasks/X*/visible/` | The one example test the agent can run |
| `tasks/R*/repo/` | The humanize snapshot for that task |
| `base/` | The budgetkit starting point for X1 to X4 |
| `reference/` | Reference fixes, used only by `selftest.py` |
| `grade.py` | Builds workspaces and grades them with hidden tests |
| `run_hard.ps1` | Runs tasks headless and logs one row per run |
| `summarize.py` | Pass rates, steps and cost per task and mode |
| `bench-mode.ps1` | Switches Claude Code between routed, direct and your own settings |
