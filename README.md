# Undervisited Radar: Rank the Next Roblox Breakout

[![Bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A deterministic forecaster that ranks small Roblox games by their potential to reach 100,000 total visits within the next 30 days. Only games with `visits < 25,000` are eligible. The competition's practice and hidden snapshots are simulated.

The live badge paths follow the round-4 kit's snapshot-stage `repo_readme` rule in `cli/makefun.mjs`, line 119274: `/badge/<slug>.svg` for the bounty and `/badge/<slug>/<owner>/<repo>/rank.svg` and `reward.svg` for this repository.

## Ranking method

The ranking method is a deterministic log-linear trend model:

1. Fit a linear regression to the logarithm of positive daily visit counts, retaining their positions in the daily history. Zero counts are excluded from the logarithmic fit.
2. Calculate the fitted trend's slope and R² to describe its growth rate and consistency.
3. Extend the fitted exponential trend over the next 30 days and combine the forecast visits with existing visits to obtain `projected_total`.
4. Rank eligible games by the following utility:

   ```text
   utility = log1p(projected_total) + 2*slope_for_score + R² + 5*favorites/max(1,visits)
   ```

   The terms combine projected scale, the slope used for scoring, fit quality, and the share of visits that became favorites.

5. Apply a week gate using the median fitted slopes of established games (`visits >= 25,000`) and eligible games. These population trends control the shortlist size: up to 10 ids in stronger growth conditions, up to 3 ids for a cautious shortlist, or an empty list when the gate indicates insufficient growth.

The same snapshot produces the same ordered output. Shortlists contain at most 10 unique eligible game ids.

## File interface

The competition runtime is Python 3.13. The command-line interface is:

```sh
python3.13 main.py [snapshot.in] [answer.out]
```

Explicit arguments select the input snapshot file and output answer file. The directory interface uses `MAKEFUN_INPUT_DIR`, default `/input`, and `MAKEFUN_OUTPUT_DIR`, default `/output`; a snapshot named `<id>.in` receives an answer named `<id>.out`.

The input is a JSON snapshot with a `games` array and daily visit histories. The answer contains the ranked game ids as compact JSON followed by a trailing newline. Only ids whose snapshot visits are strictly below 25,000 may be returned; an empty ranked list is valid.

## Practice results

Independently re-verified on December 6, 2026, using all 13 inputs from the round-4 kit. Each invocation ran `python3 main.py` with explicit input and output path arguments. This machine provides Python 3.12.3, so these direct checks used `python3` in place of the unavailable `python3.13`.

Answers were written outside the repository to `/tmp/r4-out-b/<id>.out`. Each answer was scored from the kit directory with its reference checker:

```sh
node examples/reference/checker/pack/main.ts <input> <reference> <answer>
```

The checker compares each answer with `examples/reference/<id>.out`. Scores below are the checker's own values, rounded to four decimal places. The example `ex1` requires 1.0; each of `p01`–`p12` requires at least 0.4.

| Snapshot | Verified score | Result |
| --- | ---: | --- |
| ex1 | 1.0000 | Pass |
| p01 | 0.2346 | Fail |
| p02 | 0.7654 | Pass |
| p03 | 0.7654 | Pass |
| p04 | 0.5087 | Pass |
| p05 | 0.6367 | Pass |
| p06 | 0.5857 | Pass |
| p07 | 0.6403 | Pass |
| p08 | 0.8604 | Pass |
| p09 | 0.7218 | Pass |
| p10 | 1.0000 | Pass; empty list |
| p11 | 1.0000 | Pass; empty list |
| p12 | 1.0000 | Pass; empty list |

- Mean score over `p01`–`p12`: **0.7266**.
- Practice snapshots scoring at least 0.4: **11/12**; only `p01` is below the bar.
- Practice snapshots scoring at least 0.6: **9/12**.
- Cases passing their reference bars, including `ex1`: **12/13**.
- Equivalent dev points: **92/100**, from 4 points for `ex1` and 8 points for each of the 11 passing practice snapshots.

All re-verified scores match the prior comparison values to four decimal places. The `p10`–`p12` answers are empty lists and each scores 1.0000.

Determinism check: ran `p02.in` twice into separate answer files and compared them with `cmp`; the outputs were byte-identical (exit 0).

grade-local: could not run locally (no python3.13/docker); 12/13 practice cases pass = 92/100 equivalent

The 92/100 figure is the direct-checker dev-points equivalent. The formal `grade-local` attempt is performed after the documentation commit; these practice results do not establish a hidden-test score.
