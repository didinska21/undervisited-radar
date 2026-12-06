"""Rank emerging games from recent visit histories."""

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from statistics import median
import sys


@dataclass(frozen=True)
class HistoryFit:
    slope: float
    r_squared: float
    final_log_level: float
    positive_days: int


@dataclass(frozen=True)
class RankedGame:
    game_id: str
    utility: float


def fit_positive_days(daily_visits):
    """Regress log counts on their actual calendar-day positions."""
    points = [(day, math.log(count))
              for day, count in enumerate(daily_visits) if count > 0]
    count = len(points)

    if count < 2:
        last_count = daily_visits[-1] if daily_visits else 0
        final_log = math.log(last_count) if last_count > 0 else 0.0
        return HistoryFit(0.0, 0.0, final_log, count)

    mean_day = sum(day for day, _ in points) / count
    mean_log = sum(value for _, value in points) / count
    day_variation = sum((day - mean_day) ** 2 for day, _ in points)
    log_variation = sum((value - mean_log) ** 2 for _, value in points)
    covariance = sum((day - mean_day) * (value - mean_log)
                     for day, value in points)

    slope = covariance / day_variation
    r_squared = covariance * covariance / (day_variation * log_variation) \
        if log_variation else 0.0
    r_squared = min(1.0, max(0.0, r_squared))
    final_log = mean_log + slope * (len(daily_visits) - 1 - mean_day)
    return HistoryFit(slope, r_squared, final_log, count)


def rank_value(game):
    """Build the projected-traffic utility and retain its observed slope."""
    history = game['daily_visits']
    fit = fit_positive_days(history)

    if fit.positive_days >= 4:
        daily_growth = min(0.13, max(-0.02, fit.slope)) * (0.3 + fit.r_squared)
        slope_credit = 2.0 * fit.slope
    else:
        daily_growth = 0.08
        slope_credit = 0.0

    if fit.final_log_level > 0:
        current_level = math.exp(fit.final_log_level)
    else:
        trailing_counts = history[-3:]
        current_level = (sum(trailing_counts) / len(trailing_counts)
                         if trailing_counts else 0.0)

    if daily_growth <= 0.001:
        projection_factor = 30.0
    else:
        projection_factor = (math.exp(daily_growth)
                             * math.expm1(30.0 * daily_growth)
                             / math.expm1(daily_growth))

    projected_total = game['visits'] + current_level * projection_factor
    favorite_rate = game['favorites'] / max(1, game['visits'])
    utility = (math.log1p(projected_total) + slope_credit
               + fit.r_squared + 5.0 * favorite_rate)
    return fit.slope, utility


def shortlist(snapshot):
    """Apply the market-week gate, then order eligible games by utility."""
    established_slopes = []
    eligible_slopes = []
    scored_games = []

    for game in snapshot['games']:
        if game['visits'] >= 25000:
            established_slopes.append(
                fit_positive_days(game['daily_visits']).slope)
            continue

        slope, utility = rank_value(game)
        eligible_slopes.append(slope)
        scored_games.append(RankedGame(game['id'], utility))

    established_median = median(established_slopes) if established_slopes else 0.0
    eligible_median = median(eligible_slopes) if eligible_slopes else 0.0
    if established_median < -0.018 and eligible_median < -0.014:
        return []

    ordinary_limit = 3
    limit = 10 if established_median > 0.02 else ordinary_limit
    ordered = sorted(scored_games, key=lambda item: (-item.utility, item.game_id))

    result = []
    seen_ids = set()
    for entry in ordered:
        if entry.game_id in seen_ids:
            continue
        seen_ids.add(entry.game_id)
        result.append(entry.game_id)
        if len(result) == limit:
            break
    return result


def input_path(arguments):
    """Resolve the explicit snapshot or the first file in the input mount."""
    if arguments:
        return Path(arguments[0])

    input_directory = Path(os.environ.get('MAKEFUN_INPUT_DIR', '/input'))
    available = sorted(input_directory.glob('*.in'))
    if not available:
        raise SystemExit('No snapshot .in file in the input directory')
    return available[0]


def main():
    """Read one snapshot and write its compact ranked-ID response."""
    source = input_path(sys.argv[1:])
    output_directory = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    destination = (Path(sys.argv[2]) if len(sys.argv) > 2
                   else output_directory / f'{source.stem}.out')

    with source.open(encoding='utf-8') as handle:
        snapshot = json.load(handle)
    payload = json.dumps({'ranked': shortlist(snapshot)}, separators=(',', ':')) + '\n'

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(payload, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
