"""Deterministic forecasts for games with fewer than 25,000 visits."""

import json
import math
import os
from pathlib import Path
from statistics import median
import sys


def fit_history(daily: list[int]) -> tuple[float, float, float, int]:
    """Return observed log-slope, R squared, final log level, and count."""
    points = [(day, math.log(count)) for day, count in enumerate(daily) if count > 0]
    count = len(points)
    if count < 2:
        endpoint = points[-1][1] if points else 0.0
        return 0.0, 0.0, endpoint, count

    mean_day = sum(day for day, _ in points) / count
    mean_log = sum(value for _, value in points) / count
    day_variance = sum((day - mean_day) ** 2 for day, _ in points)
    log_variance = sum((value - mean_log) ** 2 for _, value in points)
    covariance = sum((day - mean_day) * (value - mean_log) for day, value in points)
    slope = covariance / day_variance
    r_squared = covariance ** 2 / (day_variance * log_variance) if log_variance else 0.0
    r_squared = max(0.0, min(1.0, r_squared))
    endpoint = mean_log + slope * (len(daily) - 1 - mean_day)
    return slope, r_squared, endpoint, count


def forecast_visits(level: float, growth: float) -> float:
    """Sum the next 30 exponential levels with a stable geometric series."""
    if growth <= 0.001:
        return 30.0 * level
    return level * math.exp(growth) * math.expm1(30.0 * growth) / math.expm1(growth)


def game_utility(game: dict, trend: tuple[float, float, float, int]) -> float:
    slope, r_squared, endpoint, positive_days = trend
    daily = game["daily_visits"]
    recent = daily[-3:]
    level = math.exp(endpoint) if endpoint > 0.0 else sum(recent) / max(1, len(recent))
    if positive_days >= 4:
        growth = max(-0.02, min(0.13, slope)) * (0.3 + r_squared)
        slope_for_score = slope
    else:
        growth = 0.08
        slope_for_score = 0.0

    visits = game["visits"]
    projected_total = visits + forecast_visits(level, growth)
    return (
        math.log1p(projected_total)
        + 2.0 * slope_for_score
        + r_squared
        + 5.0 * game["favorites"] / max(1, visits)
    )


def rank_games(snapshot: dict) -> list[str]:
    eligible = []
    eligible_slopes = []
    established_slopes = []
    for game in snapshot["games"]:
        trend = fit_history(game["daily_visits"])
        if game["visits"] < 25_000:
            eligible.append((game, trend))
            eligible_slopes.append(trend[0])
        else:
            established_slopes.append(trend[0])

    eligible_median = median(eligible_slopes) if eligible_slopes else 0.0
    established_median = median(established_slopes) if established_slopes else 0.0
    if established_median < -0.018 and eligible_median < -0.014:
        return []
    limit = 10 if established_median > 0.02 else 3
    scored = sorted(
        ((game_utility(game, trend), game["id"]) for game, trend in eligible),
        key=lambda item: (-item[0], item[1]),
    )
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


def main() -> None:
    args = sys.argv[1:]
    if len(args) > 2:
        raise SystemExit("usage: python3.13 main.py [snapshot.in] [answer.out]")
    if args:
        input_path = Path(args[0])
    else:
        input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
        candidates = sorted(path for path in input_dir.glob("*.in") if path.is_file())
        if not candidates:
            raise SystemExit(f"No .in snapshot found in {input_dir}")
        input_path = candidates[0]

    if len(args) == 2:
        output_path = Path(args[1])
    else:
        output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        output_path = output_dir / (input_path.stem + ".out")
    with input_path.open(encoding="utf-8") as handle:
        snapshot = json.load(handle)
    answer = {"ranked": rank_games(snapshot)}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(answer, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
