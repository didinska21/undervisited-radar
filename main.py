"""Rank eligible games with a deterministic log-linear visits forecast."""

import json
import math
import os
from pathlib import Path
import statistics
import sys


def fit_trend(daily_visits):
    """Return observed log-slope, R squared, final log-level, and sample count."""
    points = [
        (day, math.log(count))
        for day, count in enumerate(daily_visits)
        if count > 0
    ]
    count = len(points)
    if count < 2:
        endpoint = points[-1][1] if points else 0.0
        return 0.0, 0.0, endpoint, count

    mean_day = sum(day for day, _ in points) / count
    mean_log = sum(log_count for _, log_count in points) / count
    day_variance = sum((day - mean_day) ** 2 for day, _ in points)
    covariance = sum(
        (day - mean_day) * (log_count - mean_log)
        for day, log_count in points
    )
    slope = covariance / day_variance
    log_variance = sum((log_count - mean_log) ** 2 for _, log_count in points)
    residual = sum(
        (log_count - (mean_log + slope * (day - mean_day))) ** 2
        for day, log_count in points
    )
    r_squared = (
        max(0.0, min(1.0, 1.0 - residual / log_variance))
        if log_variance > 0.0
        else 0.0
    )
    endpoint = mean_log + slope * (len(daily_visits) - 1 - mean_day)
    return slope, r_squared, endpoint, count


def utility(game, trend):
    """Forecast the next 30 days and apply the specified ranking utility."""
    slope, r_squared, endpoint, positive_days = trend
    daily_visits = game["daily_visits"]
    if endpoint > 0.0:
        daily_level = math.exp(endpoint)
    else:
        recent = daily_visits[-3:]
        daily_level = sum(recent) / len(recent) if recent else 0.0

    if positive_days >= 4:
        growth = max(-0.02, min(0.13, slope)) * (0.3 + r_squared)
        slope_for_score = slope
    else:
        growth = 0.08
        slope_for_score = 0.0

    if growth > 0.001:
        forecast = sum(
            daily_level * math.exp(growth * day) for day in range(1, 31)
        )
    else:
        forecast = 30 * daily_level

    visits = game["visits"]
    projected_total = visits + forecast
    return (
        math.log1p(projected_total)
        + 2 * slope_for_score
        + r_squared
        + 5 * game["favorites"] / max(1, visits)
    )


def rank_games(snapshot):
    """Use group median trends to gate the week and choose a shortlist."""
    eligible = []
    eligible_slopes = []
    established_slopes = []
    for game in snapshot["games"]:
        trend = fit_trend(game["daily_visits"])
        if game["visits"] < 25000:
            eligible_slopes.append(trend[0])
            eligible.append((game, trend))
        else:
            established_slopes.append(trend[0])

    eligible_median = statistics.median(eligible_slopes) if eligible_slopes else 0.0
    established_median = (
        statistics.median(established_slopes) if established_slopes else 0.0
    )
    if established_median < -0.018 and eligible_median < -0.014:
        return []

    limit = 10 if established_median > 0.02 else 3
    scored = [(utility(game, trend), game["id"]) for game, trend in eligible]
    scored.sort(key=lambda item: (-item[0], item[1]))
    ranked = []
    seen = set()
    for _, game_id in scored:
        if game_id in seen:
            continue
        seen.add(game_id)
        ranked.append(game_id)
        if len(ranked) == limit:
            break
    return ranked


def main():
    arguments = sys.argv[1:]
    if len(arguments) > 2:
        raise SystemExit("Usage: main.py [snapshot.in] [answer.out]")

    if arguments:
        input_path = Path(arguments[0])
    else:
        input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
        inputs = sorted(input_dir.glob("*.in"))
        if not inputs:
            raise SystemExit(f"No *.in snapshot found in {input_dir}")
        input_path = inputs[0]

    if len(arguments) == 2:
        output_path = Path(arguments[1])
    else:
        output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        output_path = output_dir / f"{input_path.stem}.out"

    snapshot = json.loads(input_path.read_text(encoding="utf-8"))
    answer = {"ranked": rank_games(snapshot)}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(answer, separators=(",", ":")) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
