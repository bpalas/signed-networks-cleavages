"""False positives and power of the two-issue transfer test on the real participation masks."""

import argparse
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import combinations
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.geometry import Unidentified, geometry
from signed_roles.margins import margin_support

from scripts.studies import cleavage_pilot, un_cleavage
from scripts.un_transfer import adjacency, axis, holm, side
from scripts.vote_replication import supreme_court

SCENARIOS = ("none", "slopes", "turn", "two", "stable")


@dataclass
class Source:
    votes: np.ndarray  # actor by decision, NaN when absent
    topic: np.ndarray
    year: np.ndarray
    fresh: np.ndarray  # decisions allowed as destinations
    areas: tuple
    windows: tuple
    draws: int
    small: float  # share of actors in the smaller camp, as in the published forecasts
    plan: list = None


def load(name):
    if name == "scotus":
        data = supreme_court(1995, 2014)
        data = data[data.topic.isin(cleavage_pilot.AREAS)]
        areas, windows, draws = cleavage_pilot.AREAS, cleavage_pilot.WINDOWS, 999
        fresh = set(data.event)
    else:
        data = un_cleavage.load_votes()
        meta = un_cleavage.families(data)
        areas, windows, draws = un_cleavage.AREAS, un_cleavage.WINDOWS, 1999
        fresh = set(meta.loc[meta.new, "event"])
    table = data.pivot(index="actor", columns="event", values="choice")
    meta = data.drop_duplicates("event").set_index("event").loc[table.columns]
    source = Source(
        table.to_numpy(float),
        meta.topic.to_numpy(),
        meta.year.to_numpy(),
        np.array([e in fresh for e in table.columns]),
        tuple(sorted(areas)),
        windows,
        draws,
        {"scotus": 4 / 9, "un": 1 / 3}[name],
    )
    source.plan = plan(source)
    return source


def plan(s):
    """Panels and destinations depend on participation only, so they are fixed once."""
    seen, out = np.isfinite(s.votes), []
    for start, split, end, finish in s.windows:
        for pair in combinations(s.areas, 2):
            others = [t for t in s.areas if t not in pair]
            prior = [(s.topic == t) & (s.year >= start) & (s.year <= split) for t in others]
            now = [(s.topic == t) & (s.year > split) & (s.year <= end) for t in others]
            panel = np.flatnonzero(np.all([seen[:, c].any(axis=1) for c in prior + now], axis=0))
            tests = [
                np.flatnonzero((s.topic == t) & (s.year > end) & (s.year <= finish) & s.fresh)
                for t in pair
            ]
            out.append((end, pair, panel, [np.flatnonzero(c) for c in now], tests))
    return out


def quadratic(x):
    """Matrix Q such that the mean balanced accuracy of camps z is 1/2 + z'Qz.

    x may hold several tables, stacked on the first axis. All share both margins.
    """
    yes, no = (x == 1).astype(float), (x == -1).astype(float)
    ny, nn = yes.sum(axis=-2, keepdims=True), no.sum(axis=-2, keepdims=True)
    agree = ny * (ny - 1) + nn * (nn - 1)
    y, n = np.swapaxes(yes, -1, -2), np.swapaxes(no, -1, -2)
    same = (yes / agree) @ y + (no / agree) @ n
    same[..., range(x.shape[-2]), range(x.shape[-2])] = 0
    cross = (yes / (ny * nn)) @ n
    return 0.25 * (same - (cross + np.swapaxes(cross, -1, -2)) / 2) / x.shape[-1]


def shuffle(x, pairs, rng):
    """Redistribute opposite votes across two decisions in every table, keeping margins."""
    for a, b in pairs:
        u, v = x[:, :, a], x[:, :, b]
        free = u * v == -1
        ups = (free & (u == 1)).sum(axis=1, keepdims=True)
        # Give the positive votes to the free actors with the smallest random keys.
        keys = np.where(free, rng.random(u.shape), 2.0)
        ordered = np.pad(np.sort(keys, axis=1), ((0, 0), (0, 1)), constant_values=2.0)
        cut = np.take_along_axis(ordered, ups, axis=1)
        u = np.where(free, np.where(keys < cut, 1.0, -1.0), u)
        x[:, :, b] = np.where(free, -u, v)
        x[:, :, a] = u


def tables(x, draws, rng, *, legacy=False):
    """Exchangeable tables (Besag and Clifford, 1989). One walk back, then many forward.

    Conditional on a common sequence of column pairs, the return from the hub
    reverses that sequence. Each elementary kernel is symmetric. The original
    and the simulated draws then have the same conditional law given the hub.
    The old independent backward schedule is retained only for reproduction.
    """
    m = x.shape[1]
    sweeps = max(4, 120 // m)
    # An actor who always votes the same way does so in every compatible table.
    mixed = (x == 1).any(axis=1) & (x == -1).any(axis=1)

    def steps():
        pairs = rng.integers([m, m - 1], size=(sweeps * m, 2))
        pairs[:, 1] += pairs[:, 1] >= pairs[:, 0]
        return pairs

    hub = x[None, mixed].copy()
    route = steps()
    shuffle(hub, route, rng)
    moved = np.repeat(hub, draws, axis=0)
    shuffle(moved, steps() if legacy else route[::-1], rng)
    if (np.nansum(moved, axis=1) != np.nansum(x[mixed], axis=0)).any():
        raise ValueError("A null table lost its margins")
    out = np.repeat(x[None], draws, axis=0)
    out[:, mixed] = moved
    return out


def forecast(votes, panel, layers, rng):
    """Frozen camps from the origin period and the matched historical rate rule."""
    pieces = [votes[np.ix_(panel, c)] for c in layers]
    try:
        z = side(geometry([axis(adjacency(x)) for x in pieces]).axis)
    except (Unidentified, ValueError):
        return None, None
    rates = np.nanmean(np.hstack(pieces), axis=1)
    low = 1 if rates[z > 0].mean() < rates[z < 0].mean() else -1
    active = np.flatnonzero(z)
    order = np.argsort(rates[active] + rng.random((100, len(active))) * 1e-10, axis=1)
    rule = np.zeros((100, len(panel)))
    rule[:, active] = 1
    np.put_along_axis(rule, active[order[:, : (z == low).sum()]], -1, axis=1)
    return z, rule


def apply(z, q):
    return ((z @ q) * z).sum(axis=-1)


def summarize_null(x, draws, rng, *, legacy=False):
    """Observed form, null tables, mean null form and draws. None without divided decisions."""
    valid = (x == 1).any(axis=0) & (x == -1).any(axis=0) & (np.isfinite(x).sum(axis=0) >= 3)
    if not valid.any():
        return None
    x = x[:, valid]
    observed = quadratic(x)
    if margin_support(x)[1]:
        return observed, None, observed, np.inf
    null = np.nan_to_num(tables(x, draws, rng, legacy=legacy).astype(np.float32))
    # The form averages over decisions, so tables side by side give its mean at once.
    part = null[:200]
    mean = quadratic(np.moveaxis(part, 0, 1).reshape(part.shape[1], -1))
    return observed, null, mean, draws


def find(cache, votes, panel, cols, draws, rng, *, legacy=False):
    """Reuse a null when the panel, the decisions and at least as many draws coincide."""
    key = (tuple(panel), tuple(cols))
    if key not in cache or (cache[key] and cache[key][3] < draws):
        cache[key] = summarize_null(votes[np.ix_(panel, cols)], draws, rng, legacy=legacy)
    return cache[key]


def tail(z, found):
    """Upper-tail p-value, or None when no table can change the statistic."""
    if found is None or found[1] is None:
        return None
    values, seen = null_values(z, found[1]), apply(z, found[0])
    if np.ptp(np.append(values, seen)) < 1e-12:
        return None
    return (1 + (values >= seen - 1e-12).sum()) / (len(values) + 1)


def assess(s, votes, seed, labels=999, screen=None, *, legacy=False):
    """Both rules on one set of votes, observed or simulated.

    Only historical simulations used an adaptive screen. Corrected tests draw
    the full number of tables for each distinct panel and destination.
    """
    if screen is not None and not legacy:
        raise ValueError("Adaptive screening is restricted to legacy simulations")
    rng = np.random.default_rng(seed)
    keys = rng.random((labels, len(votes)))
    rows, cache, tally = [], {}, {}
    for end, pair, panel, layers, tests in s.plan:
        row = {"origin": end, "first": pair[0], "second": pair[1], "p": 1.0}
        rows.append(row)
        z, rule = forecast(votes, panel, layers, rng)
        if z is None:
            row["status"] = "no axis"
            continue
        mixed = z[np.argsort(np.argsort(keys[:, panel], axis=1), axis=1)]
        cases = [
            find(cache, votes, panel, cols, screen or s.draws, rng, legacy=legacy) for cols in tests
        ]
        p = [tail(z, found) for found in cases]
        if screen and None not in p and max(p) <= 0.2:
            cases = [find(cache, votes, panel, cols, s.draws, rng, legacy=legacy) for cols in tests]
            p = [tail(z, found) for found in cases]
        for name, found, value in zip("ab", cases, p, strict=True):
            if found is None:
                continue
            observed, _, mean, _ = found
            ba = 0.5 + apply(z, observed)
            row[f"{name}_ba"] = ba
            row[f"{name}_gain"] = ba - 0.5 - apply(rule, observed).mean()
            row[f"{name}_excess"] = apply(z, observed - mean)
            if value is not None:
                total = tally.setdefault(end, [0.0, np.zeros(labels)])
                total[0] += row[f"{name}_excess"]
                total[1] += apply(mixed, observed - mean)
        if None in p:
            row["status"] = "indeterminate"
        else:
            row.update(status="ok", p=max(p), min_excess=min(row["a_excess"], row["b_excess"]))
    frame = pd.DataFrame(rows)
    if "min_excess" not in frame:
        frame["min_excess"] = np.nan
    frame["passes"] = (holm(frame.p.to_numpy()) <= 0.05) & (frame.min_excess > 0)
    origins = sorted(frame.origin.unique())
    label = np.array(
        [
            (1 + (tally[o][1] >= tally[o][0] - 1e-12).sum()) / (labels + 1) if o in tally else 1.0
            for o in origins
        ]
    )
    frame["label_p"] = frame.origin.map(dict(zip(origins, label, strict=True)))
    frame["label_passes"] = frame.origin.map(dict(zip(origins, holm(label) <= 0.05, strict=True)))
    return frame


def null_values(z, null):
    """Balanced accuracy minus one half in every null table, without building matrices."""
    yes, no = null == 1, null == -1
    ny, nn = yes.sum(axis=1), no.sum(axis=1)
    agree = ny * (ny - 1) + nn * (nn - 1)
    y, n = np.einsum("a,tad->td", z, yes), np.einsum("a,tad->td", z, no)
    total = (z**2) @ (yes[0] | no[0])
    return (0.25 * ((y * y + n * n - total) / agree - y * n / (ny * nn))).mean(axis=1)


def period_index(windows, years, *, legacy=False):
    """Label by inclusive period ends, without splitting off a window's first year."""
    ends = sorted({y for w in windows for y in (w if legacy else w[1:])})
    return np.searchsorted(ends, years)


def simulate_votes(s, scenario, strength, rng, *, legacy=False, return_camps=False):
    """Planted votes that keep participation and the expected share of yes per decision."""
    seen = np.isfinite(s.votes)
    counts = seen.sum(axis=1)
    rate = ((s.votes == 1).sum(axis=1) + 1) / (counts + 2)
    lean = np.log(rate / (1 - rate))
    lean -= lean.mean()
    actors, decisions = s.votes.shape
    # Periods follow the windows. Topics are split in two halves for the two-axis case.
    period = period_index(s.windows, s.year, legacy=legacy)
    half = dict(zip(rng.permutation(s.areas), [0, 0, 0, 1, 1, 1], strict=True))
    group = {
        "none": np.zeros(decisions, int),
        "slopes": np.zeros(decisions, int),
        "stable": np.zeros(decisions, int),
        "turn": period,
        "two": np.array([half[t] for t in s.topic]),
    }[scenario]
    base = np.where(np.arange(actors) < round(s.small * actors), -1, 1)
    camps = np.array([rng.permutation(base) for _ in range(group.max() + 1)])
    power = strength if scenario in ("turn", "two", "stable") else 0.0
    slope = np.exp(rng.normal(0, 0.75, decisions)) if scenario == "slopes" else np.ones(decisions)
    score = lean[:, None] * slope + power * camps[group].T * rng.choice([-1, 1], decisions)
    voters = np.maximum(seen.sum(axis=0), 1)
    share = np.where(seen, s.votes == 1, 0).sum(axis=0) / voters
    share = np.clip(share, 0.25 / voters, 1 - 0.25 / voters)
    low, high = np.full(decisions, -30.0), np.full(decisions, 30.0)
    for _ in range(40):
        middle = (low + high) / 2
        mean = np.where(seen, 1 / (1 + np.exp(-score - middle)), 0).sum(axis=0) / voters
        low, high = np.where(mean < share, middle, low), np.where(mean < share, high, middle)
    yes = rng.random(score.shape) < 1 / (1 + np.exp(-score - low))
    result = np.where(seen, np.where(yes, 1.0, -1.0), np.nan)
    if return_camps:
        return result, half, camps
    return result, half


STATE = {}


def excess(frame):
    return np.nanmean(frame.loc[frame.status.eq("ok"), ["a_excess", "b_excess"]])


def job(args):
    scenario, strength, seed = args
    legacy = STATE.get("legacy", False)
    votes, half = simulate_votes(
        STATE["s"], scenario, strength, np.random.default_rng(seed), legacy=legacy
    )
    frame = assess(STATE["s"], votes, seed + 1, screen=60 if legacy else None, legacy=legacy)
    # With two axes the claim is false only when the issues belong to different ones.
    judged = np.ones(len(frame), bool)
    if scenario == "two":
        judged = (frame["first"].map(half) != frame["second"].map(half)).to_numpy()
    passes = frame.passes.to_numpy() & judged
    labels = frame.label_passes.to_numpy()
    ok = frame.status.eq("ok")
    return {
        "scenario": scenario,
        "strength": strength,
        "current_any": passes.any(),
        "current_pairs": passes[judged].mean(),
        "single_raw": (frame.p[judged] <= 0.05).mean(),
        "all_pairs_one_origin": frame.passes.groupby(frame.origin).all().any(),
        "label_any": labels.any(),
        "combined_any": (passes & labels).any(),
        "combined_pairs": (passes & labels)[judged].mean(),
        "testable": ok.mean(),
        "excess": excess(frame) if ok.any() else np.nan,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["scotus", "un"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--grid", type=float, nargs="+", required=True)
    parser.add_argument(
        "--legacy", action="store_true", help="Reproduce the original PR 59 simulation and null"
    )
    args = parser.parse_args()
    STATE["legacy"] = args.legacy
    s = STATE["s"] = load(args.source)
    real = assess(s, s.votes, 1, legacy=args.legacy)
    args.output.mkdir(parents=True, exist_ok=True)
    real.to_csv(args.output / f"{args.source}-observed.csv", index=False, float_format="%.6f")
    with ProcessPoolExecutor(args.workers, mp_context=get_context("fork")) as pool:
        trial = [("stable", g, 10_000 + r) for g in args.grid for r in range(8)]
        seen = pd.DataFrame(pool.map(job, trial)).groupby("strength").excess.mean()
        target = excess(real)
        print("target excess", round(target, 4), seen.round(4).to_dict())
        if target > seen.max():
            print("NOT REACHED: using the strongest simulated excess", seen.max())
            full = float(seen.idxmax())
        else:
            full = float(np.interp(target, np.maximum.accumulate(seen), seen.index))
        jobs = [
            (name, strength, 20_000 + 1000 * i + r)
            for i, name in enumerate(SCENARIOS)
            for strength in ((full, full / 2) if name in ("turn", "two", "stable") else (0.0,))
            for r in range(args.reps)
        ]
        frame = pd.DataFrame(pool.map(job, jobs, chunksize=2))
    table = frame.groupby(["scenario", "strength"]).mean().loc[list(SCENARIOS)].reset_index()
    table.insert(2, "reps", args.reps)
    table.to_csv(args.output / f"{args.source}.csv", index=False, float_format="%.6f")
    print(table.T.to_string())


if __name__ == "__main__":
    main()
