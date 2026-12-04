[![make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Live reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/didinska21/undervisited-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

Undervisited Radar is a deterministic Python entry that ranks games with fewer
than 25,000 visits by their potential to reach 100,000 visits over the next
30 days. It combines daily visit trends, fit quality, and favorites to identify
promising games, then uses the week's overall trend to choose five picks, ten
picks, or an empty list. It uses only the Python standard library and returns
JSON containing `{"ranked":[...]}` with unique eligible game IDs.

## Method

For each game, the entry fits a straight line to the logarithm of daily visits
using **nonzero days only**, preserving their original day indices. The fit
provides a log-slope, R², and an estimated daily visit level at the end of the
observed window.

With at least four nonzero days, the projection uses a clipped, R²-shrunk
effective slope:

```text
effective_slope = clip(slope, -0.02, 0.13) × (0.3 + R²)
```

The fitted daily level and effective slope produce a 30-day exponential visit
projection. Adding those visits to the current total estimates progress toward
the **100,000-visit bar**. Effective slopes at or below 0.001 use a flat
30-day projection. The bar is the prediction target; ranking uses the projected
total rather than a separate cutoff at 100,000.

The score combines log projected total, twice the slope, R², and five times the
favorites ratio, with +1 smoothing inside the logarithm:

```text
favorites_ratio = favorites / max(1, current_visits)
score = log(projected_total + 1) + 2 × score_slope + R² + 5 × favorites_ratio
```

For games with at least four nonzero days, `score_slope` is the fitted slope.
New launches with **fewer than four nonzero days** instead use an effective
slope of **0.08** for projection and `score_slope = 0`, so a noisy two- or
three-day decline adds no slope penalty. Their fitted level, R², and favorites
still contribute as usual.

An isolated one-day spike in a longer history usually gives a poor R² because
it does not follow a sustained exponential trend. That poor fit shrinks the
effective slope and reduces the R² score contribution, discounting the spike.
Games are ordered by descending score, with ascending game IDs breaking ties.

## Week-kind gate

The gate uses the median fitted log-slope of **established games** (at least
25,000 visits) and the median for **eligible games** (fewer than 25,000 visits).
These medians use the raw fitted slopes, including for new launches.

- Return an empty list when the established median is below **−0.018** and the
  eligible median is below **−0.014**.
- Otherwise, return up to **10 picks** when the established median exceeds
  **0.02**, indicating a viral week.
- In other weeks, return up to **5 picks**.

## Validated practice results

The supplied checker was rerun for `ex1` and all twelve practice snapshots
after the launch slope refinement. The mean over **p01–p12 is 0.678817**,
with **11/12 passing at 0.4**. The example is scored separately at a bar of 1.0.

| Snapshot | Score | Picks | Result / note |
| --- | ---: | ---: | --- |
| ex1 | 1.0000 | 1 | Pass at 1.0 |
| p01 | 0.1696 | 5 | Below 0.4; known hard case |
| p02 | 0.5531 | 5 | Pass |
| p03 | 0.5531 | 5 | Pass |
| p04 | 0.5087 | 5 | Pass |
| p05 | 0.5531 | 5 | Pass |
| p06 | 0.5857 | 5 | Pass |
| p07 | 0.6403 | 10 | Pass |
| p08 | 0.8604 | 10 | Pass |
| p09 | 0.7218 | 10 | Pass |
| p10 | 1.0000 | 0 | Pass; empty-list week |
| p11 | 1.0000 | 0 | Pass; empty-list week |
| p12 | 1.0000 | 0 | Pass; empty-list week |

Against a rerun of the original raw-slope version, p06 improved from 0.5667 to
0.5857 and all other scores stayed the same. No snapshot regressed. Two runs
of p07 produced byte-identical output. Measured end-to-end Python runtime was
0.131–0.293 seconds per case on this verification host, excluding the checker.

## Run

The program reads input from `$MAKEFUN_INPUT_DIR` (default `/input`) and writes
to `$MAKEFUN_OUTPUT_DIR` (default `/output`), so it works under both the Docker
and process drivers.

With the single `*.in` file in `/input/`, run:

```sh
python3 main.py
```

The result is written to `/output/<id>.out`, using the input filename's stem
as `<id>`. If multiple input files are present, the first in sorted order is
used.

Override both paths for local testing:

```sh
python3 main.py in out
```

The output path is optional; when omitted, it defaults to `/output/<id>.out`.
There are no third-party dependencies, output is deterministic, and runtime is
roughly **0.2–0.5 seconds per case**, depending on the host and input size.
