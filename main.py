#!/usr/bin/env python3
"""Rank under-visited games by projected 30-day breakout potential.

A robust log-slope (Theil-Sen over nonzero days) is shrunk for short
histories, scaled by a staying-power factor from favorites and session
length, then projected 30 days from the recent daily level.  A spike
penalty demotes one-day wonders.  How many picks to emit is gated by
the platform drift measured on established games: in a falling week
even the best small game is unlikely to break out, so emit nothing.
"""
import json
import math
import os
from statistics import median


def robust_slope(daily):
    pts = [(i, math.log(v + 5)) for i, v in enumerate(daily) if v > 0]
    nz = len(pts)
    if nz < 2:
        return 0.0
    slopes = []
    for a in range(nz):
        ia, ya = pts[a]
        for b in range(a + 1, nz):
            ib, yb = pts[b]
            slopes.append((yb - ya) / (ib - ia))
    slope = median(slopes) * nz / (nz + 2)
    return max(-0.1, min(0.14, slope))


def game_score(g):
    daily = g.get("daily_visits") or []
    visits = g.get("visits", 0)
    staying = (
        0.7
        + 0.4 * (g.get("favorites", 0) / max(visits, 1)) * 10
        + 0.2 * g.get("avg_session_min", 0) / 50
    )
    growth = robust_slope(daily) * staying
    recent = daily[-3:]
    level = sum(recent) / len(recent) if recent else 0.0
    projected = visits + sum(level * math.exp(growth * t) for t in range(1, 31))
    total = sum(daily)
    spike = (max(daily) / total) if daily and total > 0 else 0.0
    return math.log(projected + 1) - 2 * max(spike - 0.25, 0.0)


def pick_count(games):
    ratios = []
    for g in games:
        daily = g.get("daily_visits") or []
        if g.get("visits", 0) < 25000:
            continue
        if len(daily) != 14 or g.get("days_since_release", 0) < 14:
            continue
        total = sum(daily)
        if total <= 0 or max(daily) / total >= 0.25:
            continue
        ratios.append((sum(daily[7:]) + 7) / (sum(daily[:7]) + 7))
    if not ratios:
        return 3
    drift = median(ratios)
    if drift < 0.88:
        return 0
    if drift < 0.98:
        return 3
    if drift < 1.10:
        return 6
    return 10


def rank(games):
    eligible = [g for g in games if g.get("visits", 0) < 25000]
    scored = sorted(eligible, key=lambda g: (-game_score(g), g["id"]))
    return [g["id"] for g in scored[: pick_count(games)]]


def main():
    names = sorted(os.listdir("/input"))
    if not names:
        return
    name = names[0]
    with open(os.path.join("/input", name), encoding="utf-8") as fh:
        snapshot = json.load(fh)
    ranked = rank(snapshot.get("games", []))
    os.makedirs("/output", exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join("/output", stem + ".out"), "w", encoding="utf-8") as fh:
        json.dump({"ranked": ranked}, fh)


if __name__ == "__main__":
    main()
