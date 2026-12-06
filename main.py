"""Rank small games from visit trends, fit quality, and favorite conversion."""

import json
import math
import os
from pathlib import Path
from statistics import median
import sys


def fit_history(history):
    """Fit log visits on day indices without treating pre-release zeros as data."""
    samples = [(day, math.log(visits)) for day, visits in enumerate(history)
               if visits > 0]
    observations = len(samples)
    if observations < 2:
        endpoint = math.log(history[-1]) if history and history[-1] > 0 else 0.0
        return 0.0, 0.0, endpoint, observations

    center_day = sum(day for day, _ in samples) / observations
    center_log = sum(value for _, value in samples) / observations
    day_spread = sum((day - center_day) ** 2 for day, _ in samples)
    log_spread = sum((value - center_log) ** 2 for _, value in samples)
    cross = sum((day - center_day) * (value - center_log)
                for day, value in samples)
    growth = cross / day_spread
    quality = (cross * cross / (day_spread * log_spread)) if log_spread else 0.0
    quality = min(1.0, max(0.0, quality))
    endpoint = center_log + growth * (len(history) - 1 - center_day)
    return growth, quality, endpoint, observations


def assess(game):
    """Return the observed slope for the week gate and a ranking utility."""
    history = game['daily_visits']
    growth, quality, endpoint, observations = fit_history(history)
    # A few launch days cannot support a reliable extrapolated slope.
    if observations < 4:
        forecast_growth, growth_bonus = 0.08, 0.0
    else:
        forecast_growth = min(0.13, max(-0.02, growth)) * (0.3 + quality)
        growth_bonus = 2.0 * growth

    recent = history[-3:]
    level = math.exp(endpoint) if endpoint > 0 else (
        sum(recent) / len(recent) if recent else 0.0)
    # Sum the next 30 exponential daily levels, using a flat floor near zero.
    multiplier = 30.0
    if forecast_growth > 0.001:
        multiplier = (math.exp(forecast_growth) * math.expm1(30 * forecast_growth)
                      / math.expm1(forecast_growth))
    forecast_total = game['visits'] + level * multiplier
    conversion = game['favorites'] / max(1, game['visits'])
    utility = math.log1p(forecast_total) + growth_bonus + quality + 5.0 * conversion
    return growth, utility


def rank_snapshot(snapshot):
    established, emerging, candidates = [], [], []
    for game in snapshot['games']:
        # Established games inform the platform gate, but are never candidates.
        if game['visits'] >= 25000:
            established.append(fit_history(game['daily_visits'])[0])
            continue
        growth, utility = assess(game)
        emerging.append(growth)
        candidates.append((-utility, game['id']))

    platform_drift = median(established) if established else 0.0
    emerging_drift = median(emerging) if emerging else 0.0
    if platform_drift < -0.018 and emerging_drift < -0.014:
        return []

    # Extra weak picks dilute DCG; viral weeks have more than ten breakouts.
    pick_count = 10 if platform_drift > 0.02 else 3
    ordered = sorted(candidates)  # Descending utility, ascending id on ties.
    answer, included = [], set()
    for _, game_id in ordered:
        if game_id in included:
            continue
        included.add(game_id)
        answer.append(game_id)
        if len(answer) >= pick_count:
            break
    return answer


def run():
    if len(sys.argv) >= 2:
        source = Path(sys.argv[1])
    else:
        input_root = Path(os.environ.get('MAKEFUN_INPUT_DIR', '/input'))
        choices = sorted(input_root.glob('*.in'))
        if not choices:
            raise SystemExit('No snapshot .in file in the input directory')
        source = choices[0]

    output_root = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    destination = Path(sys.argv[2]) if len(sys.argv) >= 3 else output_root / (source.stem + '.out')
    with source.open(encoding='utf-8') as stream:
        snapshot = json.load(stream)
    serialized = json.dumps({'ranked': rank_snapshot(snapshot)}, separators=(',', ':')) + '\n'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(serialized, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    run()
