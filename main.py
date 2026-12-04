import glob
import json
import math
import os
import sys


def number(value, default=0.0):
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        return default
    return value if math.isfinite(value) else default


def safe_exp(value):
    return math.exp(max(-700.0, min(700.0, value)))


def median(values):
    if not values:
        return 0.0
    values = sorted(values)
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return (values[middle - 1] + values[middle]) / 2.0


def trend(daily):
    points = [(index, math.log(value))
              for index, value in enumerate(daily) if value > 0]
    count = len(points)
    if count < 2:
        fitlast = math.log(daily[-1]) if daily and daily[-1] > 0 else 0.0
        return 0.0, 0.0, fitlast, count

    mean_x = sum(x for x, _ in points) / count
    mean_y = sum(y for _, y in points) / count
    variance_x = sum((x - mean_x) ** 2 for x, _ in points)
    covariance = sum((x - mean_x) * (y - mean_y) for x, y in points)
    slope = covariance / variance_x
    variance_y = sum((y - mean_y) ** 2 for _, y in points)
    residual = sum((y - (mean_y + slope * (x - mean_x))) ** 2
                   for x, y in points)
    r2 = max(0.0, min(1.0, 1.0 - residual / variance_y)) if variance_y else 0.0
    fitlast = mean_y + slope * (len(daily) - 1 - mean_x)
    return slope, r2, fitlast, count


def game_score(game, visits):
    raw_daily = game.get("daily_visits", [])
    if not isinstance(raw_daily, list):
        raw_daily = []
    daily = [max(0.0, number(value)) for value in raw_daily]
    slope, r2, fitlast, count = trend(daily)
    score_slope = 0.0 if count < 4 else slope
    effective = (max(-0.02, min(0.13, slope)) * (0.3 + r2)
                 if count >= 4 else 0.08)
    last_three = daily[-3:]
    last3mean = sum(value / len(last_three) for value in last_three)
    level = safe_exp(fitlast) if fitlast > 0 else last3mean
    if effective <= 0.001:
        projected_sum = 30.0 * level
    else:
        projected_sum = (level * safe_exp(effective)
                         * (safe_exp(30.0 * effective) - 1.0)
                         / (safe_exp(effective) - 1.0))
    projected_total = visits + projected_sum
    favorites = max(0.0, number(game.get("favorites", 0)))
    favorite_ratio = favorites / max(1.0, visits)
    score = math.log(projected_total + 1.0) + 2.0 * score_slope + r2 + 5.0 * favorite_ratio
    return slope, score


def rank_games(data):
    games = data.get("games", []) if isinstance(data, dict) else []
    if not isinstance(games, list):
        games = []
    established_slopes, eligible_slopes, candidates = [], [], []
    for game in games:
        if not isinstance(game, dict):
            continue
        visits = max(0.0, number(game.get("visits", 0)))
        slope, score = game_score(game, visits)
        if visits >= 25000:
            established_slopes.append(slope)
        else:
            eligible_slopes.append(slope)
            game_id = game.get("id")
            if isinstance(game_id, str):
                candidates.append((score, game_id))

    med_est = median(established_slopes)
    med_elig = median(eligible_slopes)
    if med_est < -0.018 and med_elig < -0.014:
        return []
    limit = 10 if med_est > 0.02 else 5
    ranked, seen = [], set()
    for _, game_id in sorted(candidates, key=lambda item: (-item[0], item[1])):
        if game_id not in seen:
            seen.add(game_id)
            ranked.append(game_id)
            if len(ranked) == limit:
                break
    return ranked


def main():
    # Env vars resolve the harness mounts under both Docker and process drivers.
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
    else:
        input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        inputs = sorted(glob.glob(os.path.join(input_dir, "*.in")))
        if not inputs:
            raise SystemExit("No .in file found in /input")
        input_path = inputs[0]
    stem = os.path.splitext(os.path.basename(input_path))[0]
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(output_dir, stem + ".out")
    with open(input_path, encoding="utf-8") as source:
        data = json.load(source)
    result = {"ranked": rank_games(data)}
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as target:
        json.dump(result, target, ensure_ascii=True, separators=(",", ":"))
        target.write("\n")


if __name__ == "__main__":
    main()
