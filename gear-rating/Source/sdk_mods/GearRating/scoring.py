"""Gear Rating scoring model. Pure maths: no game or SDK imports, so it can be tested alone.

A weapon's score is its expected damage per second once misses and recoil are
taken off. Scores only mean something against guns of the same type, so every
type carries its own idea of how far away you shoot and how much each stat matters.

Facts read from the game's data (see README):
  * The card's Accuracy is the gun's Spread: accuracy% = 100 * (1 - Spread / 12).
  * Recoil Reduction is the per-shot accuracy impulse. Each shot adds to a pool
    that drains at 8 per second after a 0.2 second pause in firing.

Everything in the TUNING section is an estimate to be calibrated in game.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# --- facts from the game data -------------------------------------------------
SPREAD_AT_ZERO_ACCURACY = 12.0
RECOIL_POOL_CAP = 12.0
RECOIL_DECAY_PER_SECOND = 8.0
RECOIL_DECAY_DELAY = 0.2

# --- TUNING (estimates, not game data) ----------------------------------------
# type: (engagement distance in units, how much of the recoil pool reaches the
#        cone (slow guns recover between shots and scope in), headshot share)
TYPES: dict[str, tuple[float, float, float]] = {
    "sniper": (4000.0, 0.05, 0.35),
    "revolver": (1800.0, 0.30, 0.25),
    "rifle": (2000.0, 0.50, 0.15),
    "repeater": (1500.0, 0.50, 0.12),
    "smg": (1200.0, 0.60, 0.08),
    "shotgun": (600.0, 0.10, 0.05),
}
BODY_RADIUS = 36.0  # units; the size of a human target
ELEMENT_BONUS = {"incendiary": 0.15, "shock": 0.20, "corrosive": 0.15, "explosive": 0.25}


@dataclass(frozen=True)
class Weapon:
    kind: str
    damage: float
    pellets: float
    fire_interval: float
    clip_size: float
    shot_cost: float
    reload_time: float
    spread: float
    recoil_impulse: float
    burst_count: float = 0.0
    crit_bonus: float = 0.0
    element: str | None = None
    element_level: int = 1
    path_share: float = 1.0  # share of bullets that stay on target (zig-zag bullets)


def accuracy_percent(spread: float) -> float:
    return 100.0 * (1.0 - spread / SPREAD_AT_ZERO_ACCURACY)


def hit_chance(cone_degrees: float, distance: float) -> float:
    """Chance a shot, spread evenly over the cone, lands on a body-sized target."""
    reach = distance * math.tan(math.radians(max(cone_degrees, 0.01)))
    return min(1.0, (BODY_RADIUS / reach) ** 2)


def magazine_hits(weapon: Weapon, distance: float, recoil_weight: float) -> float:
    """Expected hits over a magazine, with recoil building shot by shot."""
    shots = max(1, int(weapon.clip_size // max(weapon.shot_cost, 1)))
    interval = weapon.fire_interval
    recoil, total = 0.0, 0.0
    for _ in range(shots):
        cone = min(SPREAD_AT_ZERO_ACCURACY, weapon.spread + recoil_weight * recoil)
        total += hit_chance(cone, distance)
        recoil = min(RECOIL_POOL_CAP, recoil + weapon.recoil_impulse)
        idle = max(0.0, interval - RECOIL_DECAY_DELAY)
        recoil = max(0.0, recoil - RECOIL_DECAY_PER_SECOND * idle)
    return total


@dataclass(frozen=True)
class Report:
    score: float
    hit_rate: float  # average share of shots that land over a magazine


def weapon_score(weapon: Weapon) -> float | None:
    report = weapon_report(weapon)
    return None if report is None else report.score


def weapon_report(weapon: Weapon) -> Report | None:
    """Expected damage per second and how often shots land, or None if unreadable."""
    if weapon.damage <= 0 or weapon.fire_interval <= 0 or weapon.kind not in TYPES:
        return None
    distance, recoil_weight, headshot = TYPES[weapon.kind]
    shots = max(1, int(weapon.clip_size // max(weapon.shot_cost, 1)))
    hits = magazine_hits(weapon, distance, recoil_weight)

    pauses = 0.0
    if weapon.burst_count > 0:
        pauses = -(-shots // weapon.burst_count) * weapon.fire_interval
    span = shots * weapon.fire_interval + pauses + weapon.reload_time

    per_hit = weapon.damage * max(weapon.pellets, 1) * weapon.path_share
    per_hit *= 1.0 + headshot * weapon.crit_bonus
    if weapon.element in ELEMENT_BONUS:
        per_hit *= 1.0 + ELEMENT_BONUS[weapon.element] * min(max(weapon.element_level, 1), 4)
    return Report(hits * per_hit / span, hits / shots)


def shield_score(capacity: float, recharge_rate: float, recharge_delay: float,
                 breather: float = 10.0) -> float:
    """Capacity plus what it recharges in a breather, never more than one full bar."""
    regained = max(0.0, recharge_rate * (breather - recharge_delay))
    return capacity + min(capacity, regained)
