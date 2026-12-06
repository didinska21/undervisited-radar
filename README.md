[![make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

A deterministic Python 3.13 forecaster for make.fun's simulated game snapshots.
It ranks games below 25,000 visits by their potential to reach 100,000 total
visits within 30 days. The program uses only the standard library and writes
at most ten unique eligible IDs as compact JSON.

## Forecast and ranking

For each game, fit a straight line to `log(daily_visits)` on positive days,
keeping the original day indices. Leading zeros before release do not become
observations. The fit supplies a daily log-slope, R², and fitted log level at
the end of the history. Fewer than two observations give slope and R² zero.

Use the exponential of the fitted log level when that log level is positive;
otherwise use the mean of the last three daily counts. With at least four
positive days, the projected daily growth is:

```text
effective = clamp(slope, -0.02, 0.13) * (0.3 + R²)
```

Shorter histories use `effective = 0.08` and omit the slope bonus from ranking.
Their fitted level, R², and favorite conversion still contribute. Effective
growth at or below 0.001 projects 30 times the daily level. Otherwise sum the
exponential daily levels for future days 1 through 30. Add current visits to
obtain `projected_total`, then rank by:

```text
utility = log(1 + projected_total) + 2 * score_slope + R²
          + 5 * favorites / max(1, current_visits)
```

Here `score_slope` is zero for fewer than four positive days and the observed
slope otherwise. This is a ranking utility, not a calibrated probability or
a hard cutoff at 100,000. Lower fit quality reduces both projected growth and
the direct R² bonus. IDs break score ties in ascending lexical order.

## Week-kind gate and shortlist length

Compute median observed slopes separately for established games with at least
25,000 visits and eligible games below that boundary. Include short-history
slopes in these medians; use zero for an empty group.

- Return no picks when the established median is below -0.018 **and** the
  eligible median is below -0.014.
- Otherwise return up to ten picks when the established median exceeds 0.02.
- Return up to three picks in other weeks.

The public no-breakout weeks have established medians from -0.02471 to
-0.02193; quiet weeks range from -0.01189 to -0.00313. Viral weeks range from
0.02632 to 0.02734. The gate thresholds lie inside the observed separations.

The scoring denominator penalizes extra picks beyond the breakout count.
Testing ordinary list lengths 1 through 10 favored three, including when p01
was excluded from selection. Against five picks, three improves four practice
scores without reducing any. Viral weeks retain ten picks to capture more of
their larger breakout sets. Names, creators, and dates do not affect ranking.

## Practice results

Verified per-snapshot scores from the kit checker:

| Snapshot | Score | Note |
| --- | ---: | --- |
| ex1 | 1.0000 | Example |
| p01 | 0.2346 | Known structural failure, accepted |
| p02 | 0.7654 | |
| p03 | 0.7654 | |
| p04 | 0.5087 | |
| p05 | 0.6367 | |
| p06 | 0.5857 | |
| p07 | 0.6403 | |
| p08 | 0.8604 | |
| p09 | 0.7218 | |
| p10 | 1.0000 | Empty shortlist |
| p11 | 1.0000 | Empty shortlist |
| p12 | 1.0000 | Empty shortlist |

The mean across p01–p12 is **0.7266**: **11/12** score at least 0.4,
**9/12** score at least 0.6, and **12/12** score at least 0.2. All three
no-breakout weeks (p10–p12) return empty lists. The p01 structural failure is
an accepted limitation of this build.

`grade-local` scored **92/100 (12/13)**. Its two executions of the entry
produced byte-identical outputs, confirming determinism in that check.

The shortlist policy uses up to **3 picks in ordinary weeks** and up to
**10 picks in viral weeks**, subject to the week-kind gate above. Trimming
ordinary-week shortlists lifted the practice mean from **0.6788** in the
first build to **0.7266**.

## File interface

```sh
python3.13 main.py snapshot.in answer.out
```

Both path arguments are optional. Without an input argument, read the first
lexically sorted `*.in` from `MAKEFUN_INPUT_DIR`, default `/input`. Without an
output argument, write `<input-stem>.out` in `MAKEFUN_OUTPUT_DIR`, default
`/output`. The program creates the output directory when needed.

Output is `{"ranked":["g123",...]}` followed by one newline. It requires no
network, external model, or third-party package. The repository is MIT licensed.
