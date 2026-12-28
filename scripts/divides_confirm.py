"""Confirmation of experiment 10 with the votes of the US House of Representatives.

`rehearse` runs the whole procedure on the Senate, already explored. `confirm` downloads and opens
the House, never used in this project. It refuses to run if the protocol or the code changed after
the last seal, or if there is already a verdict. An opening spends its seal, so a run that breaks
needs a new one before it can be repeated. Every seal and every opening stays written.

    .venv/bin/python -m scripts.divides_confirm rehearse
    .venv/bin/python -m scripts.divides_confirm seal
    .venv/bin/python -m scripts.divides_confirm confirm
"""

import hashlib
import json
import sys
import time
from datetime import UTC, datetime

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_RAW, ROOT

from scripts import divides

PROTOCOL = divides.OUT / "protocol.md"
SEAL = divides.OUT / "protocol-seal.json"
CODE = ("divides_confirm", "divides", "layer_bench", "reach_change")
RUNS = {"rehearse": ("S", divides.SENATE), "confirm": ("H", range(1, 119))}
# First year of the changes in which the Senate surely loses more than a fifth of its division.
SHIFTS = ("1791", "1821", "1823", "1849")
CHANCE = 0.10  # share of sure changes that intervals of 90 % give when nothing changes
FEWEST = 10  # cases needed to answer
SHUFFLES = 10_000


def check(name, cases, holds, value=np.nan, low=np.nan, high=np.nan):
    row = {"check": name, "cases": cases, "value": value, "low": low, "high": high}
    return row | {"result": {True: "holds", False: "fails", None: "undetermined"}[holds]}


def above(name, d, measure, limit, cases=None):
    """Holds if the whole interval is above the limit, and fails if it is all below."""
    cases = len(d) if cases is None else cases
    if cases < FEWEST:
        return check(name, cases, None)
    value, low, high = divides.resampled(d, divides.block(d), measure)
    holds = True if low > limit else False if high < limit else None
    return check(name, cases, holds, value, low, high)


def shifts(d):
    """Are the known shifts below the rest? The value is the gap, and low and high the p value."""
    named = d["from"].isin(SHIFTS)
    if named.sum() < len(SHIFTS) - 1:
        return check("known shifts", int(named.sum()), None)
    rng, kept, k = np.random.default_rng(0), d.kept.to_numpy(), int(named.sum())
    found = d.kept[named].mean()
    drawn = np.array([rng.permutation(kept)[:k].mean() for _ in range(SHUFFLES)])
    chance = (1 + (drawn <= found).sum()) / (1 + SHUFFLES)
    gap = found - d.kept[~named].mean()
    return check("known shifts", k, bool(chance < 0.05), gap, chance, chance)


def answer(rows):
    """What the protocol says of the central question. Without good controls it says nothing."""
    result = {r["check"]: r["result"] for r in rows}
    if any(v != "holds" for k, v in result.items() if k.startswith("control")):
        return "not interpretable"
    both = result["1a strength changes"], result["1b sides stay"]
    known = {("holds", "holds"): "the sides stay", ("holds", "fails"): "the sides change too"}
    return known.get(both, "no answer")


def verdict(d, far):
    """The checks of the protocol, in order. The first three say if the measure can be trusted."""
    seen = d[d.factor.notna()]
    same, now = (seen[seen.kind == k] for k in ("control", "change"))
    false, calm = same.sure.mean(), same.kept.mean()
    flat = divides.resampled(same, divides.block(same), divides.by_strength)
    near = divides.alike(far[far.factor.notna()]).astype({"from": str})
    ends = [(near.years == 2 * k).sum() for k in (min(divides.AHEAD), max(divides.AHEAD))]
    rows = [
        check("control, strength", len(same), bool(false <= CHANCE), false),
        check("control, sides", len(same), bool(calm >= 0.95), calm),
        check("control, weak divisions", len(same), bool(flat[1] <= 0), *flat),
        above("1a strength changes", now, lambda x: x.sure.mean(), CHANCE),
        above("1b sides stay", now[now.sure], lambda x: x.kept.mean(), divides.LEAST_KEPT),
        above("2 weak divisions lose their sides", now, divides.by_strength, 0),
        above("3 sides wear at equal strength", near, divides.wear, 0, min(ends)),
        shifts(now),
    ]
    central = {"check": "answer", "cases": int(now.sure.sum()), "result": answer(rows)}
    return pd.DataFrame([*rows, central])


def undated(chamber, numbers):
    """Roll calls without a date. They are left out, because they belong to no day."""
    files = [DATA_RAW / "voteview" / divides.file(chamber, n, "rollcalls") for n in numbers]
    empty = [pd.read_csv(f, usecols=["date"]).date.isna() for f in files]
    return sum(e.sum() for e in empty), sum(map(len, empty))


def digest():
    code = [ROOT / "scripts" / f"{n}.py" for n in CODE]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [PROTOCOL, *code]}


def past():
    return json.loads(SEAL.read_text()) if SEAL.exists() else []


def log(event, **more):
    now = {"event": event, "at": datetime.now(UTC).isoformat(timespec="seconds")} | more
    SEAL.write_text(json.dumps([*past(), now], indent=2) + "\n")
    print(json.dumps(now))


def used():
    """There is a verdict, so the reserve is spent."""
    return (divides.OUT / "confirm-tests.csv").exists()


def seal():
    if used():
        raise SystemExit("The reserve was already used.")
    log("sealed", sha256=digest())


def main(name):
    began = time.time()
    chamber, numbers = RUNS[name]
    if name == "confirm":
        seals = [e for e in past() if e["event"] == "sealed"]
        if not seals:
            raise SystemExit("The protocol is not sealed.")
        if used():
            raise SystemExit("The reserve was already used.")
        if past()[-1]["event"] != "sealed":
            raise SystemExit("The last seal was already opened. Write what broke and seal again.")
        if seals[-1]["sha256"] != digest():
            raise SystemExit("The protocol or the code changed after the seal.")
        log("opened")
        divides.download(chamber, numbers)
    found, far = divides.congresses(chamber, numbers), divides.distances(chamber, numbers)
    seen = found[(found.kind == "change") & found.factor.notna()]
    if name == "confirm":  # the Senate already has its tables
        divides.write("map-house.csv", found)
        divides.write("distances-house.csv", far)
        divides.write("summary-house.csv", divides.summarise(found))
        divides.write("thirds-house.csv", divides.thirds(seen))
        divides.write("eras-house.csv", divides.eras(seen))
    tests = verdict(found, far)
    divides.write(f"{name}-tests.csv", tests)
    print(tests.round(3).to_string(index=False))
    print(divides.summarise(found).round(2).T.to_string())
    print(divides.thirds(seen).round(2).to_string(index=False))
    print(divides.eras(seen).round(2).to_string(index=False))
    print("roll calls without a date: {} of {}".format(*undated(chamber, numbers)))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    seal() if sys.argv[1] == "seal" else main(sys.argv[1])
