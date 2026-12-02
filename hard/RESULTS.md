# Hard set results: Weave Router vs Opus 5.5

Eight harder tasks, three runs each in each mode, 48 runs in total. Each run had a cap of 25 agent steps, and `grade.py` graded it afterward with tests the agent never saw.

## Results

| | Weave Router | Opus 5.5 direct |
|---|---|---|
| Runs passed | **21 of 24** (88%) | **24 of 24** (100%) |
| 95% interval for the pass rate | 69% to 96% | 86% to 100% |
| Cost of all 24 runs at list price | **$0.61** | $13.19 |
| Cost per passing run | **$0.029** | $0.55 |
| Mean wall time per run | 182 s | **93 s** |
| Mean agent steps per run | 24.8 | **15.1** |
| Runs that stopped at the step cap | 11 | **0** |
| Runs that added their own tests | 0 | 9 |

- **Weave missed 3 of 24 runs, and Opus missed none.** With 24 runs each, that gap is suggestive but not proven: a Fisher exact test gives p = 0.23.
- **Weave cost about 19 times less per passing run** at list price.
- **Weave took about twice as long** and 1.6 times as many steps, and it ran into the step cap in 11 runs where Opus never did. All 3 of its misses came from runs that hit the cap.

Cost uses list prices on both sides: the Weave dashboard's catalog cost and the `total_cost_usd` that `claude -p` reports for Opus. Subscription plans change what anyone actually pays.

## Each task

| Task | Weave passes | Weave steps | Weave model | Opus passes | Opus steps |
|---|---|---|---|---|---|
| X1 | 2 of 3 | 26, 35, 26 | MiMo V2.6 Flash | 3 of 3 | 21, 18, 20 |
| X2 | 3 of 3 | 21, 17, 20 | MiMo V2.6 Flash | 3 of 3 | 7, 5, 6 |
| X3 | 3 of 3 | 26, 18, 26 | DeepSeek V4.1 Flash | 3 of 3 | 10, 13, 12 |
| X4 | 3 of 3 | 26, 29, 26 | DeepSeek V4.1 Flash | 3 of 3 | 18, 16, 11 |
| R1 | 2 of 3 | 26, 28, 26 | MiMo V2.6 Flash | 3 of 3 | 17, 14, 20 |
| R2 | 3 of 3 | 21, 26, 37 | MiMo V2.6 Flash | 3 of 3 | 16, 16, 13 |
| R3 | 3 of 3 | 20, 17, 20 | MiMo V2.6 Flash | 3 of 3 | 12, 8, 16 |
| R4 | 2 of 3 | 27, 26, 26 | MiMo V2.6 Flash, plus Ling 3.0 Flash once | 3 of 3 | 26, 20, 28 |

Step counts come from `num_turns` in the `claude -p` output, which can run past the cap of 25 by a few.

## What the misses were

| Run | Hidden test it missed |
|---|---|
| X1, run 1 | Half-to-even rounding on the exact product: 45 cents at a rate of 0.7 is exactly 31.5 and should round to 32, but float math gives 31.4999 |
| R1, run 1 | The carry test itself: `intword(10**24 - 1)` still came out as 1000.0 sextillion for some units |
| R4, run 2 | Far-future dates in `naturaltime` and a large negative delta in `precisedelta` |

## How Weave routed

- **One model per session.** Each run used a single model from start to end. The only exception was one R4 run that began on Ling 3.0 Flash and moved to MiMo V2.6 Flash.
- **The model depended on the task, not on how the run went.** X3 and X4 went to DeepSeek V4.1 Flash all three times, and every other task went to MiMo V2.6 Flash. Weave kept the same model through repeated test errors and step-cap runs, and it never moved up to a stronger model.
- **Claude Code saw the real model names.** Each assistant message in the transcripts names the model that answered, for example `xiaomi/mimo-v2.6-flash`. The cost total is still wrong because Claude Code prices the session by the requested model, `weave-auto`, which the Weave setup maps to Opus.

## Checks

- `selftest.py` passes on every task: the starting code fails the grader and the reference fix passes it.
- No run looked at the hidden tests. The runner searched every transcript for their paths.
- The 9 Opus runs that changed test files only added new tests and removed no lines. The grader restores the original tests before grading, so those additions could not affect any grade.
- I reproduced all 3 Weave misses from their saved diffs and confirmed which hidden test each one missed.

## Limits

- Three runs per task is still few, so the pass-rate gap is not statistically firm.
- The step cap of 25 is tight for Weave's models, and a higher cap would likely raise Weave's pass rate along with its cost and time.
- Four tasks are my own and four come from one library.
