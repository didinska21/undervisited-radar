# Undervisited Radar: Rank the Next Roblox Breakout

[![make.fun bounty](https://make.fun/badge/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![make.fun rank](https://make.fun/badge/rank/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![make.fun reward](https://make.fun/badge/reward/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A deterministic Python 3.13 standard-library entry for ranking games below
25,000 visits by their forecast breakout potential.

## Ranking method

For each game, fit a least-squares line to the natural logarithms of its
positive daily visit counts. Keep the original day numbers so that zeros
before first activity are omitted without shifting later observations or
closing gaps. The fit supplies an observed daily log-slope, an R² clamped
to [0, 1], and an extrapolated log-level at the final day of the history.
With fewer than two positive days, slope and R² are zero; the endpoint is
the logarithm of the latest positive count when present, otherwise zero.
A constant log-history also has R² zero.

The projected daily level is `exp(endpoint)` when the fitted endpoint is
positive; otherwise it is the mean of the last three daily counts. For a
history with at least four positive days, forecast growth is the observed
slope clamped to [-0.02, 0.13], multiplied by `(0.3 + R²)`. Shorter histories
use growth 0.08 and a zero slope bonus.

When growth exceeds 0.001, forecast visits are the sum of
`projected_daily_level * exp(growth * day)` for days 1 through 30.
Otherwise, forecast visits are `30 * projected_daily_level`. Add current
visits to obtain `projected_total`, then rank by decreasing utility:

```text
log1p(projected_total) + 2 * slope_for_score + R²
    + 5 * favorites / max(1, visits)
```

Here `slope_for_score` is the observed slope for histories with at least
four positive days, and zero for shorter histories. Equal utilities are
ordered by ascending game id, and repeated ids appear only once.

Week assessment uses the median observed slope separately for eligible
games (`visits < 25,000`) and established games (`visits >= 25,000`). Include
the zero slopes of histories with fewer than two positive observations;
a missing group has median zero. If the established median is below
-0.018 and the eligible median is below -0.014, return an empty ranking.
Otherwise return up to ten ids when the established median exceeds 0.02,
and up to three ids in every other week. Established games contribute to
week assessment and are never selected.

## File interface

```text
python3.13 main.py [snapshot.in] [answer.out]
```

The input is one JSON object containing `snapshot_date` and `games`. Each
game supplies `id`, `name`, `creator`, `visits`, `favorites`,
`avg_session_min`, `days_since_release`, and `daily_visits` in chronological
order. The normal history has 14 counts; the shorter public example is
also accepted. Ranking uses daily visits, current visits, and favorites.

With no input path, select the lexically first `*.in` file in
`MAKEFUN_INPUT_DIR`, defaulting to `/input`. With no output path, write
`<input-stem>.out` in `MAKEFUN_OUTPUT_DIR`, defaulting to `/output`.
Missing output directories are created, including parents of an explicit
output path. The answer is compact UTF-8 JSON with one trailing newline:

```json
{"ranked":["g123","g456"]}
```

The list holds at most ten distinct eligible ids and may be empty. The
program uses no network access or randomness. For local verification on
a machine with Python 3.12, run the same command with `python3`.

## Practice results

Practice results table to be filled in after verification.
