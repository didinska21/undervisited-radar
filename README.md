# Undervisited Radar: Rank the Next Roblox Breakout

[![make.fun competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![make.fun rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![make.fun reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

## Ranking method

The program fits a line to the natural logarithms of each game's positive daily visit counts, keeping their original day positions. Zeros, including the days before a launch first becomes active, do not enter the regression. The fit provides an observed daily log-slope, an R squared value clamped to [0, 1], and a fitted log level at the final day. With fewer than two positive days, slope and R squared are zero and the endpoint uses the latest positive count's logarithm, or zero if there is none.

The projected daily level is the exponential of the fitted endpoint when that endpoint is positive; otherwise it is the mean of the last three daily counts. For at least four positive days, forecast growth is the observed slope clamped to [-0.02, 0.13] and multiplied by (0.3 + R squared). Shorter histories use growth 0.08 and receive no slope bonus. Growth above 0.001 produces a forecast by summing the next 30 exponential daily levels; otherwise the forecast is 30 times the projected daily level. Adding current visits gives the projected total.

Candidates are ordered by this utility, highest first:

```text
log1p(projected_total) + 2 * slope_for_score + R_squared
    + 5 * favorites / max(1, visits)
```

Here `slope_for_score` is the observed slope when there are at least four positive days, and zero otherwise. Equal utilities are ordered by ascending game id, and ids are deduplicated.

Only games with fewer than 25,000 visits are eligible. Games with at least 25,000 visits help assess the week. The median observed slope is calculated separately for eligible and established games, including zero slopes from insufficient history; an absent group has median zero. If the established median is below -0.018 and the eligible median is below -0.014, the answer is empty. Otherwise, the shortlist contains up to ten eligible ids when the established median exceeds 0.02, and up to three in other weeks.

The method is deterministic and uses Python's standard library. Game names, creators, snapshot dates, session lengths, and release ages do not affect its ranking.

## File interface

Use Python 3.13 with the standard library only; the same source also runs on Python 3.12.

```sh
python3.13 main.py [snapshot.in] [answer.out]
```

The input is one JSON snapshot with a `games` array. Each game supplies `id`, `visits`, `favorites`, and `daily_visits`; the other snapshot fields may be present. The implementation also handles the public example's seven-day histories.

Without an input path, the program selects the lexically first `*.in` file in `MAKEFUN_INPUT_DIR`, which defaults to `/input`. Without an output path, it writes `<input-stem>.out` under `MAKEFUN_OUTPUT_DIR`, which defaults to `/output`. Missing output directories are created, including parents of an explicit output path.

The output is compact JSON of the form `{\"ranked\":[\"g123\",\"g456\"]}` followed by one newline. An empty result is `{\"ranked\":[]}`. The answer is written to the output file.

## Practice results

Scored with the kit's reference checker on all 13 public snapshots (Python 3.12.3; grade-local with Docker was not available on this VM). Grade-local-equivalent: **92/100** — 12 of 13 cases pass their bars.

| Snapshot | Score | Bar | Result |
|----------|------:|----:|--------|
| ex1 | 1.0000 | 1.0 | pass |
| p01 | 0.2346 | 0.4 | fail |
| p02 | 0.7654 | 0.4 | pass |
| p03 | 0.7654 | 0.4 | pass |
| p04 | 0.5087 | 0.4 | pass |
| p05 | 0.6367 | 0.4 | pass |
| p06 | 0.5857 | 0.4 | pass |
| p07 | 0.6403 | 0.4 | pass |
| p08 | 0.8604 | 0.4 | pass |
| p09 | 0.7218 | 0.4 | pass |
| p10 | 1.0000 | 0.4 | pass |
| p11 | 1.0000 | 0.4 | pass |
| p12 | 1.0000 | 0.4 | pass |

Mean over p01–p12: **0.7266**. 11/12 scored ≥0.4, 9/12 scored ≥0.6, 12/12 scored ≥0.2. p01 is the sole miss — a known structural miss on a declining three-day launch. p10–p12 returned empty lists (no-breakout weeks) and scored 1.0000. Two full runs produced byte-identical outputs (deterministic).
