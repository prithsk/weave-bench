# Weave Router vs Opus 5.5 on 12 coding tasks

I pointed Claude Code at the Weave Router and ran 12 Python tasks on a small budgeting library, and then I ran the same 12 tasks with Claude Opus 5.5 direct. Each task ran headless with `claude -p` in a fresh session on a clean copy of the repo, and a task counted as a pass only when `python check.py <task>` passed both the task's own tests and the 8-test regression suite.

## Results

| | Weave Router | Opus 5.5 direct |
|---|---|---|
| Tasks passed | 12 of 12 | 12 of 12 |
| Cost for E2 to H4, 11 tasks | about $0.09 | $3.09 |
| Mean wall time per task | 29.3 s | 32.9 s |
| Mean agent steps per task | 10.8 | 6.2 |
| Tokens for E2 to H4 | 2.20M | 2.14M |
| Models that answered | Ling 3.0 Flash, MiMo V2.6 Flash, DeepSeek V4.1 Flash | claude-opus-5-5 |

Agent steps by difficulty:

| Tasks | Weave Router | Opus 5.5 direct |
|---|---|---|
| Easy, E2 to E4 | 6, 8, 6 | 6, 8, 6 |
| Medium, M1 to M4 | 6, 11, 11, 10 | 7, 7, 5, 5 |
| Hard, H1 to H4 | 17, 14, 18, 12 | 6, 8, 5, 5 |

## What I found

- Both setups passed every task, so this task set was too easy to separate the two on quality.
- Weave cost about 34 times less than Opus for the same 11 tasks.
- Wall time came out close, and Weave was a little faster per task.
- Weave needed about twice as many agent steps on the hard tasks, so its models got there with more trial and error.
- Claude Code priced the routed runs at $2.73 because it treats `weave-auto` as Opus, while the Weave dashboard showed about $0.09.
- The model mix moved between sessions. My first session went almost all to Ling 3.0 Flash, and the scripted batch sent 0 new requests to Ling and split between MiMo V2.6 Flash with 44 requests and DeepSeek V4.1 Flash with 29.

## How I measured

- Direct cost comes from `total_cost_usd` in the `claude -p` JSON output.
- Routed cost comes from the Weave dashboard total, read before and after each batch, since the dashboard rounds to whole cents and has no per-session view. E2 cost $0.01 and the 10-task batch from E3 to H4 cost $0.08.
- E1 in routed mode ran by hand before the runner existed, so I leave it out of the averages above.
- `bench-mode.ps1` switched modes and turned off my memory hooks in both, so one run could not recall another run's fix. Both modes used the same effort setting.

## Limits

- Each task ran once per mode, so these numbers have no error bars.
- I wrote the tasks myself, and the repo is small.
- The runner kept each run's final message but not its code diff, so I checked the fixes from those messages and from `check.py`, not from a saved diff of every run.

## Files

- `TASKS.md` holds the 12 task prompts, and `tests/` holds the checks.
- `run_bench.ps1`, `reset.ps1` and `bench-mode.ps1` run the benchmark.
- `results.csv` has one row per run, and `runs/` has the raw JSON from each `claude -p` run.
