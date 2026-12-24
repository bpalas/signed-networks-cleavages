"""Precision per sign of the frozen 2019 camps against chance, by quarter. Descriptive, added
after the reserved quarters were opened. See docs/research/derstandard-2022.md."""

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import (
    EXTRA,
    LATER,
    ORIGIN,
    OUT,
    RESERVED,
    camps,
    pair_counts,
    shared,
    strata,
)
from scripts.derstandard_transfer import PAIRS, rate_sides
from scripts.un_transfer import permute

TOPICS = PAIRS[0]
FIELDS = ["voter", "comment", "sign", "topic"]
REPS = 1000


def read(quarter, topics):
    path = OUT / f"{quarter}.parquet"
    return pd.read_parquet(path, columns=FIELDS, filters=[("topic", "in", list(topics))])


def measures(agree, differ, sides, weights=None):
    """Per-sign precision and recall. One row per partition, or per actor weighting.

    `agree` and `differ` are symmetric pair indicators. Sides are +1, -1 or 0 (no forecast).
    """
    z = np.atleast_2d(sides).astype(float)
    u = abs(z) if weights is None else abs(z) * weights
    v = z if weights is None else z * weights

    def split(m):
        total = np.einsum("ij,ij->i", u @ m, u)
        cross = np.einsum("ij,ij->i", v @ m, v)
        return (total + cross) / 2, (total - cross) / 2

    (tp, fn), (fp, tn) = split(agree), split(differ)
    return {
        "agree_precision": tp / (tp + fp),
        "conflict_precision": tn / (tn + fn),
        "agree_recall": tp / (tp + fn),
        "conflict_recall": tn / (tn + fp),
        "conflict_share": (fp + tn) / (tp + fn + fp + tn),
    }


def rows(quarter, topic, held, side, rate, count, old, rng):
    a, d = pair_counts(held, len(side))
    np.fill_diagonal(a, 0)
    np.fill_diagonal(d, 0)
    for scope, keep in (("all", True), ("new", ~old)):
        agree, differ = ((a > d) & keep).astype(float), ((a < d) & keep).astype(float)
        value = measures(agree, differ, side)
        null = measures(agree, differ, permute(rng, side, strata(rate, count))[:REPS])
        rates = measures(agree, differ, rate_sides(rate, side, rng, 20))
        weights = rng.exponential(size=(REPS, len(side)))
        boot = measures(agree, differ, np.tile(side, (REPS, 1)), weights)
        active = np.outer(side, side) != 0
        row = {"quarter": quarter, "topic": topic, "scope": scope, "voters": len(side)}
        row["pairs"] = int(((agree + differ) * active).sum() / 2)
        row["conflict_share"] = value["conflict_share"][0]
        for name, base in (
            ("agree", 1 - row["conflict_share"]),
            ("conflict", row["conflict_share"]),
        ):
            key = name + "_precision"
            x, y = value[key][0], null[key]
            row[key] = x
            row[key + "_low"], row[key + "_high"] = np.percentile(boot[key], [2.5, 97.5])
            row[name + "_base"] = base
            row[name + "_shuffled"] = y.mean()
            row[name + "_rates"] = rates[key].mean()
            row[name + "_p"] = (1 + (y >= x).sum()) / (1 + len(y))
            row[name + "_recall"] = value[name + "_recall"][0]
        yield row


def main():
    train = read(ORIGIN, ["panorama", "wirtschaft", "sport", "web"])
    side = camps(train)
    negative = (train.sign < 0).groupby(train.voter).agg(["sum", "size"])
    base = negative["sum"].sum() / negative["size"].sum()
    rate, count = (negative["sum"] + base) / (negative["size"] + 1), negative["size"]
    past = pd.concat([train, read(ORIGIN, TOPICS)])[["voter", "comment"]]
    del train
    out = []
    for k, quarter in enumerate(sorted([*LATER, *EXTRA, *RESERVED])):
        votes = read(quarter, TOPICS)
        voters = np.intersect1d(side.index, votes.voter.unique())

        def recode(x, voters=voters):
            x = x[x.voter.isin(voters)]
            return x.assign(voter=np.searchsorted(voters, x.voter.to_numpy()))

        old = shared(recode(past), len(voters))
        z, r, c = (x.reindex(voters).to_numpy() for x in (side, rate, count))
        for t, topic in enumerate(TOPICS):
            rng = np.random.default_rng([81, k, t])
            held = recode(votes[votes.topic == topic])
            out += rows(quarter, topic, held, z, r, c, old, rng)
        print(quarter, flush=True)
    path = ROOT / "docs" / "research" / "derstandard-precision.csv"
    pd.DataFrame(out).to_csv(path, index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
