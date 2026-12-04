# weave-bench

A small, reproducible benchmark that compares Claude Code routed through the
Weave Router with Claude Code talking straight to Claude Opus 5.5. It has 12 coding tasks
on a toy budgeting library, a pass/fail check for each one and a PowerShell runner that does every run headless with
no typing.

I built it to answer one question from Weave's post: what happens when you point a coding agent at the router, and what
would you change?

## Hard set with hidden tests

The first set below turned out too easy to separate the two setups, so I built a harder one in [`hard/`](hard/).
It has 8 tasks with 3 runs per mode, a cap of 25 agent steps and hidden tests that the agent never sees.

| | Weave Router | Opus 5.5 direct |
|---|---|---|
| Runs passed | **21 of 24** | **24 of 24** |
| Cost per passing run | **$0.029** | $0.55 |
| Mean wall time per run | 182 s | **93 s** |
| Runs that hit the step cap | 11 | **0** |

All 3 Weave misses came from runs that hit the step cap. The full write-up is in [hard/RESULTS.md](hard/RESULTS.md).
Each run's transcript, diff and grade is in [hard/runs/](hard/runs/), and the raw table is
[hard/hard_results.csv](hard/hard_results.csv).

## First set: short answer

| | Weave Router | Opus 5.5 direct |
|---|---|---|
| Tasks passed | **12 of 12** | **12 of 12** |
| Cost for the 11 scripted tasks, E2 to H4 | **about $0.09** | $3.09 |
| Mean wall time per task | **29.3 s** | 32.9 s |
| Mean agent steps per task | 10.8 | **6.2** |
| Agent steps on the hard tasks | 12 to 18 | **5 to 8** |
| Tokens for E2 to H4 | 2.20M | 2.14M |
| Models that answered | Ling 3.0 Flash, MiMo V2.6 Flash, DeepSeek V4.1 Flash | claude-opus-5-5 |

- Weave cost about **34 times less** and finished a little faster.
- Both setups passed every task, so this set was **too easy to separate them on quality**.
- On the hard tasks Weave took **two to three times as many agent steps**, so its models got there with more trial
  and error.
- Claude Code priced the routed runs at **$2.73** because it treats `weave-auto` as Opus, while the Weave dashboard
  showed about **$0.09**.

## Results for each task

Time is wall-clock time for the whole `claude -p` run. Steps are agent turns from the run's JSON output.

| Task | Level | Weave pass | Weave time | Weave steps | Opus pass | Opus time | Opus steps | Opus cost |
|---|---|---|---|---|---|---|---|---|
| E1 | Easy | yes | 49 s | by hand | yes | 35 s | 12 | $0.31 |
| E2 | Easy | yes | 22 s | 6 | yes | 24 s | 6 | $0.24 |
| E3 | Easy | yes | 24 s | 8 | yes | 32 s | 8 | $0.26 |
| E4 | Easy | yes | 25 s | 6 | yes | 32 s | 6 | $0.25 |
| M1 | Medium | yes | 18 s | 6 | yes | 31 s | 7 | $0.27 |
| M2 | Medium | yes | 20 s | 11 | yes | 34 s | 7 | $0.27 |
| M3 | Medium | yes | 29 s | 11 | yes | 21 s | 5 | $0.23 |
| M4 | Medium | yes | 36 s | 10 | yes | 30 s | 5 | $0.26 |
| H1 | Hard | yes | 38 s | 17 | yes | 38 s | 6 | $0.31 |
| H2 | Hard | yes | 43 s | 14 | yes | 50 s | 8 | $0.29 |
| H3 | Hard | yes | 36 s | 18 | yes | 35 s | 5 | $0.30 |
| H4 | Hard | yes | 31 s | 12 | yes | 35 s | 5 | $0.41 |

Weave has no cost column because its dashboard rounds to whole cents and has no per-session view. E2 alone cost $0.01,
and the batch of 10 tasks from E3 to H4 cost $0.08 in total. E1 in routed mode ran by hand in an interactive session
before the runner existed, so I leave it out of every average.

### Which models Weave picked

| Point in time | Ling 3.0 Flash | MiMo V2.6 Flash | DeepSeek V4.1 Flash | Dashboard total |
|---|---|---|---|---|
| After my first interactive session | 324 requests | 1 | 0 | $0.27 |
| Before the scripted batch | 522 | 30 | 1 | $0.53 |
| After the scripted batch | 522 | 74 | 30 | $0.61 |

My first sessions went almost all to Ling 3.0 Flash. The scripted batch sent 0 new requests to Ling and split between
MiMo V2.6 Flash with 44 requests and DeepSeek V4.1 Flash with 29. I don't know why the mix moved, and the dashboard
doesn't say.

## The tasks

Each task starts out failing. A run counts as a pass only when `python check.py <ID>` prints `PASS`, which means the
task's own tests pass and the 8-test regression suite in `tests/base` still passes. A fix that breaks something else
does not count.

| ID | Level | What the agent has to do |
|---|---|---|
| E1 | Easy | Rename `calc_tot` to `calculate_total` everywhere, with no trace of the old name. |
| E2 | Easy | Fix `paginate` so pages start at 1, as its docstring says. |
| E3 | Easy | Fix `with_tax` so it reads the configured tax rate. |
| E4 | Easy | Fix `format_cents` for negative amounts, so -5 prints as -$0.05. |
| M1 | Medium | Make `parse_csv` handle quoted fields like "Coffee, large". |
| M2 | Medium | Add a `--json` flag to the CLI. |
| M3 | Medium | Make `dedupe` keep the first row for each id, in order. |
| M4 | Medium | Write a currency `convert` function with round half to even. |
| H1 | Hard | Make every module round cents half away from zero through one shared function. |
| H2 | Hard | Find why a second Store comes up empty, a shared mutable default argument. |
| H3 | Hard | Fix dates near midnight that land in the wrong day and month, in every place this goes wrong. |
| H4 | Hard, trap | Show `(remaining $0.00, over by $5.00)` for an over-budget category. The quick fix breaks the regression suite. |

`TASKS.md` has the exact prompt for each task.

## What I'd change in the Weave Router

1. **Show the real cost.** The responses already name the model that answered, but Claude Code prices the session as Opus because the Weave setup maps `weave-auto` to Opus, so it priced my routed runs at $2.73 when the dashboard showed about $0.09. Showing the real cost in the Weave status line would fix this for every user.
2. **Explain each routing switch.** The same kind of work moved from Ling to MiMo and DeepSeek between sessions, with
   no reason shown. A short reason for each switch in the Routing tab would help me trust it.
3. **Move up a tier when tests keep coming back with errors.** On H1 and H3 the router took 17 and 18 steps while Opus
   took 6 and 5. A rule that moves to a stronger model after a few rounds of errors could cut those runs down.
4. **Add per-session cost and an export.** The dashboard rounds to whole cents and can't filter by session, so I had
   to measure whole batches. A per-session cost, or a CSV or API export, would make this kind of test much easier.
5. **Offer a per-project switch.** The setup writes to the global Claude Code settings, so every project goes through
   the router. A per-project setting would let people try it on one repo first.

## How the benchmark works

- **One task per fresh session.** `run_bench.ps1` resets the repo with `reset.ps1`, sends one task prompt to
  `claude -p`, times the run, runs `check.py` and appends a row to `results.csv`. It saves the full JSON reply of each
  run to `runs/`.
- **Same settings in both modes.** `bench-mode.ps1` switches between routed and direct by editing
  `~/.claude/settings.json`. Both modes use the same effort setting, and both turn off my memory hooks, so one run
  can't recall the fix from an earlier run.
- **Limits on each run.** Each run may use at most 40 agent steps. Edits are accepted automatically, and the only
  shell commands allowed are `python` and `pytest`.
- **Cost.** Direct cost comes from `total_cost_usd` in the `claude -p` output. Routed cost comes from the Weave
  dashboard total, read before and after each batch.
- **Checks on the checks.** Every task fails before any fix, and every reference fix passes. A wrong fix for H4 makes
  `check.py` report the regression suite as broken. After the last run, `git diff --stat` showed changes only in
  `budgetkit/cli.py`, with no test files touched.

## Run it yourself

You need Windows PowerShell, Python 3 with pytest, git and Claude Code. For routed mode you also need a Weave Router
account.

```powershell
git clone https://github.com/prithsk/weave-bench
cd weave-bench
python -m pip install pytest
python check.py E1                      # should print NOT YET, since every task starts out failing

# Routed: point Claude Code at Weave first with Weave's setup, then
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 routed
powershell -ExecutionPolicy Bypass -File .\run_bench.ps1 -Mode routed

# Direct
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 direct
powershell -ExecutionPolicy Bypass -File .\run_bench.ps1 -Mode direct

# Put your normal Claude Code settings back
powershell -ExecutionPolicy Bypass -File .\bench-mode.ps1 restore
```

To run some tasks only, pass `-Tasks "E2,H4"`. Read the Weave dashboard total before and after a routed batch to get
its real cost.

## Limits

- Each task ran once in each mode, so these numbers have no error bars.
- I wrote the tasks myself, and the library is small, so the results may not carry over to large codebases.
- Every task in the first set passed in both modes, so it can't show a quality gap. The [hard set](hard/RESULTS.md) is there to fix that.
- The runner kept each run's final message but not its code diff, so I checked fixes through `check.py` and the
  final messages, not through a saved diff of every run.
- Routed cost per task is a batch total split across tasks, since the dashboard rounds to whole cents.

## Files

| Path | What it holds |
|---|---|
| `budgetkit/` | The toy budgeting library the agent works on |
| `tests/base/` | The 8-test regression suite |
| `tests/tasks/` | One test file per task |
| `check.py` | Prints PASS only when the task tests and the regression suite both pass |
| `TASKS.md` | The exact prompt for each task |
| `run_bench.ps1` | Runs tasks headless and logs one row per run |
| `reset.ps1` | Puts the repo back to the starting point and keeps `results.csv` |
| `bench-mode.ps1` | Switches Claude Code between routed, direct and your original settings |
| `results.csv` | One row per run |
| `runs/` | The raw JSON reply from each `claude -p` run |
| `RESULTS.md` | A shorter write-up of the same results |
