"""Study 13. When can the transfer test identify a shared division? Known answers, real margins.

python scripts/studies/identification.py <output> --system scotus --reps 100 --positions 1500
python scripts/studies/identification.py <output> --check    # the panel against pilots 11 and 12
"""

import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.geometry import Unidentified, geometry, overlap, unit_rows
from signed_roles.margins import margin_support
from signed_roles.paths import ROOT
from signed_roles.plant import plant

from scripts.margin_transfer import path
from scripts.studies import cleavage_pilot as pilot
from scripts.studies import un_cleavage
from scripts.un_transfer import adjacency, axis, holm, side

SEED = 20261228
EP_TOPICS = ("2", "3", "4", "6", "7", "8")
EP_WINDOWS = ((2019, 2020, 2021, 2022), (2020, 2021, 2022, 2023), (2021, 2022, 2023, 2024))
CONDITIONS = (
    ("tendencies", 0.0),
    *(("stable", t) for t in (1.0, 2.0, 4.0)),
    *(("turn", t) for t in (1.0, 2.0, 4.0)),
    ("mixed", 2.0),
    ("weights", 2.0),
)
MAJOR = 0.8  # of the decisions on the leading division when only the weights change


@dataclass(frozen=True)
class Origin:
    year: int
    tables: dict  # (period, topic) -> people by decisions, period in prior, origin, test
    camps: np.ndarray


def divided(x):
    """Decisions that the pilots score. It depends on the margins only."""
    yes, no = (x == 1).sum(axis=0), (x == -1).sum(axis=0)
    return x[:, (yes > 0) & (no > 0) & (yes + no >= 3)]


def scores(tables):
    try:
        return np.array([axis(adjacency(x)) for x in tables])
    except ValueError as exc:
        raise Unidentified(str(exc)) from exc


def load(system):
    """Topics and origins. Of the test period only the margins are used later on."""
    fresh = None
    if system == "scotus":
        data, topics, windows = pilot.supreme_court(1995, 2014), pilot.AREAS, pilot.WINDOWS
    elif system == "un":
        data, topics, windows = un_cleavage.load_votes(), un_cleavage.AREAS, un_cleavage.WINDOWS
        meta = un_cleavage.families(data)
        fresh = set(meta.loc[meta.new, "event"])
    else:
        from scripts.panel_sources import ep

        events, votes = ep()
        data = votes[votes.choice != 0].merge(events, left_on="event", right_index=True)
        data["year"] = data.date.str[:4].astype(int)
        topics, windows = EP_TOPICS, EP_WINDOWS
    data = data[data.topic.isin(topics)].dropna(subset=["choice"])
    return topics, [prepare(data, topics, w, fresh) for w in windows]


def prepare(data, topics, window, fresh=None):
    start, split, end, finish = window
    spans = {"prior": (start, split), "origin": (split + 1, end), "test": (end + 1, finish)}
    parts = {
        (p, t): data[data.year.between(*span) & (data.topic == t)]
        for p, span in spans.items()
        for t in topics
    }
    past = [set(d.actor) for (p, _), d in parts.items() if p != "test"]
    actors = pd.Index(sorted(set.intersection(*past)))
    tables = {}
    for (p, t), d in parts.items():
        if p == "test" and fresh is not None:
            d = d[d.event.isin(fresh)]
        x = pilot.matrix(d, actors)
        tables[p, t] = divided(x) if p == "test" else x
    z = side(geometry(scores([tables["origin", t] for t in topics])).axis)
    return Origin(end, tables, np.where(z == 0, 1, z))


def unrelated(camps, rng, limit=0.05, tries=1000):
    """The same division with the people shuffled, and almost no overlap with the first one."""
    u = camps - camps.mean()
    for _ in range(tries):
        w = rng.permutation(camps)
        if (u @ (w - w.mean())) ** 2 <= limit * (u @ u) ** 2:
            return w
    raise ValueError("No unrelated division")


def scenario(name, theta, topics, source, rng, sweeps=40):
    """One simulated origin and the topics whose test follows the division of the past."""
    u, w = source.camps, unrelated(source.camps, rng)
    follow = {"stable": topics, "mixed": rng.permutation(topics)[: len(topics) // 2]}.get(name, ())
    tables = {}
    for (p, t), x in source.tables.items():
        m = x.shape[1]
        if name == "weights":
            first = rng.random(m) < (1 - MAJOR if p == "test" else MAJOR)
        else:
            first = np.full(m, p != "test" or t in follow)
        tables[p, t] = plant(x, np.where(first[:, None], u, w), theta, rng, sweeps)
    return tables, set(follow)


def family(topics, tables, seed, positions):
    """The rule of the pilots for every pair of an origin. One path serves all pairs of a topic."""
    axes = {p: scores([tables[p, t] for t in topics]) for p in ("prior", "origin")}
    pairs = list(combinations(range(len(topics)), 2))
    rows, sides = [], []
    for pair in pairs:
        keep = [k for k in range(len(topics)) if k not in pair]
        row = {"first": topics[pair[0]], "second": topics[pair[1]], "p": 1.0, "excess": np.nan}
        try:
            before, now = (geometry(axes[p][keep]) for p in ("prior", "origin"))
            row.update(dimension=now.dimension, memory=overlap(before, now))
            sides.append(side(now.axis))
        except Unidentified:
            sides.append(None)
        rows.append(row)
    results = {}
    for k, topic in enumerate(topics):
        x = tables["test", topic]
        mine = [i for i, pair in enumerate(pairs) if k in pair and sides[i] is not None]
        if not x.shape[1] or not mine:
            continue
        draws, at = path(np.array([sides[i] for i in mine]), x, [seed, k], size=positions)
        for column, i in zip(draws.T, mine, strict=True):
            fixed = np.ptp(column) < 1e-12
            p = 1.0 if fixed else np.mean(column >= column[at] - 1e-12)
            results[i, k] = p, column[at] - column.mean(), fixed
    for i, pair in enumerate(pairs):
        found = [results.get((i, k)) for k in pair]
        if None in found:
            rows[i]["mobile"] = False
            continue
        rows[i]["mobile"] = not any(f[2] for f in found)
        rows[i]["excess"] = min(f[1] for f in found)
        if rows[i]["mobile"]:
            rows[i]["p"] = max(f[0] for f in found)
    return rows


def mechanism(topics, tables):
    """How much of the test axis the past explains, with its first axis and with its first two."""
    try:
        past = unit_rows(scores([tables[p, t] for p in ("prior", "origin") for t in topics]))
        test = [tables["test", t] for t in topics if tables["test", t].shape[1]]
        after = scores(test)
        after = geometry(after[np.ptp(after, axis=1) > 1e-10]).axis
    except (Unidentified, ValueError):
        return {}
    basis = np.linalg.svd(past, full_matrices=False)[2][:2]
    part = (basis @ after) ** 2
    return {"one_axis": part[0], "two_axes": part.sum()}


def replicate(job):
    condition, rep, positions = job
    name, theta = CONDITIONS[condition]
    topics, origins = STATE
    rows, facts = [], []
    for k, source in enumerate(origins):
        rng = np.random.default_rng([SEED, condition, rep, k])
        tables, follow = scenario(name, theta, topics, source, rng)
        found = family(topics, tables, int(rng.integers(2**31)), positions)
        for row in found:
            row.update(origin=source.year, true={row["first"], row["second"]} <= follow)
        rows += found
        facts.append(mechanism(topics, tables) | {"origin": source.year})
    frame = pd.DataFrame(rows).assign(scenario=name, theta=theta, rep=rep)
    frame["holm"] = holm(frame.p)
    frame["declared"] = (frame.holm <= 0.05) & (frame.excess > 0)
    frame["nominal"] = (frame.p <= 0.05) & (frame.excess > 0)
    return frame, pd.DataFrame(facts).assign(scenario=name, theta=theta, rep=rep)


def share(state):
    global STATE
    STATE = state


def summarize(frame):
    """False positives per whole family, power per true pair."""
    for (name, theta), g in frame.groupby(["scenario", "theta"], sort=False):
        true, false = g[g.true], g[~g.true]
        row = {"scenario": name, "theta": theta, "reps": g.rep.nunique()}
        row["mobile_pairs"] = g.mobile.mean()
        for rule in ("declared", "nominal"):
            if len(true):
                each = true.groupby("rep")[rule].mean()
                row[f"power_{rule}"], row[f"power_{rule}_se"] = each.mean(), each.sem()
            if len(false):
                each = false.groupby("rep")[rule].any()
                row[f"family_error_{rule}"], row[f"family_error_{rule}_se"] = (
                    each.mean(),
                    np.sqrt(each.mean() * (1 - each.mean()) / len(each)),
                )
                row[f"pair_error_{rule}"] = false[rule].mean()
        if len(true):
            row["power_mobile"] = true[true.mobile].declared.mean()
        row["excess"] = g[g.mobile].excess.mean()
        row["dimension"], row["memory"] = g.dimension.mean(), g.memory.mean()
        yield row


def support(topics, origins):
    for source in origins:
        for t in topics:
            x = source.tables["test", t]
            yes, no = (x == 1).sum(axis=0), (x == -1).sum(axis=0)
            switches, unique = margin_support(x) if x.shape[1] else (0, True)
            yield {
                "origin": source.year,
                "topic": t,
                "people": len(source.camps),
                "smaller_camp": int(min((source.camps > 0).sum(), (source.camps < 0).sum())),
                "divided": x.shape[1],
                "median_minority": np.median(np.minimum(yes, no)) if x.shape[1] else np.nan,
                "switches": switches,
                "unique_table": unique,
            }


def auc(positive, negative):
    ranks = pd.Series(np.r_[positive, negative]).rank().to_numpy()
    n, m = len(positive), len(negative)
    return (ranks[:n].sum() - n * (n + 1) / 2) / (n * m)


def tell(facts):
    """Can the past tell a turn from a change of weights? AUC of a lower share after a turn."""
    now = facts[facts.theta == 2]
    groups = {k: g for k, g in now.groupby("scenario")}
    for rival in ("stable", "weights"):
        row = {"turn_against": rival}
        for name in ("one_axis", "two_axes"):
            a, b = groups[rival][name].dropna(), groups["turn"][name].dropna()
            row |= {f"{name}_auc": auc(a, b), f"{name}_turn": b.mean(), f"{name}_rival": a.mean()}
        yield row


def check():
    """Real votes, only for the two pilots already published."""
    for system in ("scotus", "un"):
        topics, origins = load(system)
        rows = [
            r | {"origin": o.year}
            for o in origins
            for r in family(topics, o.tables, SEED + o.year, 1500)
        ]
        now = pd.DataFrame(rows)
        now["holm"] = holm(now.p)
        now["declared"] = (now.holm <= 0.05) & (now.excess > 0)
        old = pd.read_csv(ROOT / f"docs/studies/{system}/pairs.csv")
        both = now.merge(old, on=["origin", "first", "second"], suffixes=("", "_old"))
        measured = both.dropna(subset=["excess", "min_excess"])
        yield {
            "system": system,
            "pairs": len(both),
            "same_decision": int((both.declared == both.passes_null).sum()),
            "declared": int(both.declared.sum()),
            "declared_pilot": int(both.passes_null.sum()),
            "excess": measured.excess.mean(),
            "excess_pilot": measured.min_excess.mean(),
            "largest_gap": (measured.excess - measured.min_excess).abs().max(),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--system", choices=["scotus", "un", "ep"])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--positions", type=int, default=1500)
    parser.add_argument("--workers", type=int, default=11)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    def write(name, rows):
        table = pd.DataFrame(rows)
        table.to_csv(args.output / f"{name}.csv", index=False, float_format="%.6f")
        print(table.round(3).to_string(index=False), flush=True)

    if args.check:
        return write("panel-check", check())
    began, state = time.time(), load(args.system)
    write(f"support-{args.system}", support(*state))
    jobs = [(c, r, args.positions) for r in range(args.reps) for c in range(len(CONDITIONS))]
    with ProcessPoolExecutor(args.workers, initializer=share, initargs=(state,)) as pool:
        frames, facts = zip(*pool.map(replicate, jobs), strict=True)
    frame, facts = pd.concat(frames), pd.concat(facts)
    frame.to_parquet(args.output / f"pairs-{args.system}.parquet")
    facts.to_parquet(args.output / f"facts-{args.system}.parquet")
    write(f"power-{args.system}", summarize(frame))
    write(f"mechanism-{args.system}", tell(facts))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
