"""Conservative decision rule for the predeclared Chile B2 family."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Topic:
    gain_pp: float
    p: float
    positive: int
    negative: int
    available: int
    variable_null: bool


@dataclass(frozen=True)
class Contrast:
    topics: tuple[Topic, Topic]
    power_lower: float
    calibrated: bool


def decide(plan, results: dict[str, Contrast]):
    """Missing contrasts stay in the Holm denominator. Inputs are aggregate only."""
    family = plan["family"]
    if not family or len(set(family)) != len(family) or results.keys() - set(family):
        raise ValueError("Invalid family or unregistered contrast")
    rows = {}
    for key in family:
        result = results.get(key)
        row = rows[key] = {"p": 1.0, "status": "indeterminado", "gain_pp": None}
        if result is None:
            continue
        if len(result.topics) != 2 or not 0 <= result.power_lower <= 1:
            raise ValueError("Expected two topics and a valid power bound")
        eligible = result.calibrated and result.power_lower >= plan["minimum_joint_power"]
        for t in result.topics:
            pairs = t.positive + t.negative
            if not (0 <= t.p <= 1 and isfinite(t.gain_pp) and -100 <= t.gain_pp <= 100):
                raise ValueError("Invalid p-value or gain")
            if min(t.positive, t.negative) < 0 or pairs > t.available:
                raise ValueError("Inconsistent pair counts")
            eligible &= (
                t.variable_null
                and min(t.positive, t.negative) >= plan["minimum_per_sign"]
                and pairs >= plan["minimum_coverage"] * t.available
            )
        if eligible:
            row.update(
                p=max(t.p for t in result.topics),
                gain_pp=min(t.gain_pp for t in result.topics),
                status="sin_respaldo",
            )
    adjusted = 0.0
    for i, row in enumerate(sorted(rows.values(), key=lambda x: x["p"])):
        adjusted = min(1.0, max(adjusted, (len(rows) - i) * row["p"]))
        row["p_holm"] = adjusted
        if adjusted <= plan["alpha"] and row["gain_pp"] is not None and row["gain_pp"] > 0:
            row["status"] = "respaldo"
    return rows
