[![make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

Undervisited Radar estimates which eligible games have the strongest near-term
visit potential. It uses a deterministic log-linear trend model and Python's
standard library.

## Ranking method

For each game's daily visit history, the program fits a line to the logarithms
of positive daily counts, retaining their original day numbers. Zeros before
the first observed activity are omitted. The regression provides a daily
log-slope, an R² fit score clamped to the unit interval, and an extrapolated
log level at the final day. With fewer than two positive days, slope and R²
are zero; the endpoint uses the log of the latest positive count, when present.

The projected daily level is the exponential of the fitted endpoint when that
endpoint is positive, and otherwise the mean of the last three daily counts.
Histories containing at least four positive days use a slope clamped to
[-0.02, 0.13], scaled by `0.3 + R²`, as forecast growth. Shorter histories use
0.08 forecast growth and receive no slope bonus. For growth above 0.001, the
forecast sums the next 30 exponential daily levels; at or below that boundary,
it uses 30 times the projected daily level. Current visits are added to this
projection.

Games are ordered by this utility:

```text
log1p(projected_total) + 2 * slope_for_score + R²
  + 5 * favorites / max(1, visits)
```

`slope_for_score` is the observed slope for histories with at least four
positive days and zero otherwise. Utility ties resolve by ascending game ID.
Repeated IDs are included only once.

## Week gate and shortlist

Games below 25,000 visits are eligible candidates. Games at or above that
threshold are established: they affect the week assessment but cannot be
selected. The program takes the median observed slope in each group, including
short-history zeros; a missing group has median zero.

- If the established median is below -0.018 and the eligible median is below
  -0.014, the result is an empty ranking.
- Otherwise, an established median above 0.02 allows up to ten IDs.
- All other weeks return up to three IDs.

## Practice results

Reference-checker practice scores:

| Snapshot | Score | Note |
| --- | ---: | --- |
| ex1 | 1.0000 | Full score. |
| p01 | 0.2346 | Declining three-day launch; structural miss. |
| p02 | 0.7654 | Above 0.6. |
| p03 | 0.5087 | At least 0.4. |
| p04 | 0.6367 | Above 0.6. |
| p05 | 0.5857 | At least 0.4. |
| p06 | 0.6403 | Above 0.6. |
| p07 | 0.8604 | Above 0.6. |
| p08 | 0.7218 | Above 0.6. |
| p09 | 1.0000 | Full score. |
| p10 | 1.0000 | No-breakout week; empty list. |
| p11 | 1.0000 | No-breakout week; empty list. |
| p12 | 1.0000 | No-breakout week; empty list. |

Across p01–p12, the mean score is **0.7461**. Scores reached at least 0.4 in
11 cases, at least 0.6 in 9 cases, and at least 0.2 in 12 cases. All three
no-breakout weeks return empty lists. Grade-local scored **92/100 (12/13)**;
determinism runs were byte-identical.

## File interface

```sh
python3.13 main.py [snapshot.in] [answer.out]
```

Both paths may be omitted. Without an input path, the program selects the
lexically first `*.in` file in `MAKEFUN_INPUT_DIR`, defaulting to `/input`.
Without an output path, it writes `<input-stem>.out` under
`MAKEFUN_OUTPUT_DIR`, defaulting to `/output`; missing output directories are
created as needed.

The response is compact JSON of the form `{"ranked":[...]}` with one trailing
newline. No packages beyond Python 3.13's standard library are required. See
`LICENSE` for the license terms.
