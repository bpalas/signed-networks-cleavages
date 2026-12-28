"""Do the two camps coincide with the political groups? First half of H3 in experiment 09.

The camps are the two sides of the leading axis, learnt from every signed relation of a window
without looking at the groups. A person coincides when they sit in the camp where most of their
group is. A lopsided division coincides a lot by chance, so groups are also shuffled.

    python -m scripts.reach_camps
"""

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_INTERIM

from scripts import layer_bench as bench
from scripts import reach

REPS = 500
SMALLEST = 5  # members of a group
LOOSE = ["NI", "unknown"]  # members of the European Parliament without a group


def side(s):
    """Camp of every actor and the share of the second eigenvalue over the first."""
    degree = np.abs(s).sum(axis=0)
    d = 1 / np.sqrt(degree + degree.mean())
    values, vectors = bench.eigsh(s * d[:, None] * d, k=2, which="LA", v0=np.ones(len(s)))
    first = np.argmax(values)
    return (vectors[:, first] > 0).astype(int), values.min() / values.max()


def coincide(camp, group):
    """Share of people in the camp where most of their group sits."""
    table = np.zeros((group.max() + 1, 2))
    np.add.at(table, (group, camp), 1)
    return table.max(axis=1).sum() / len(camp)


def compare(camp, label, rng):
    label = pd.Series(label)
    ok = label.map(label.value_counts()).fillna(0).to_numpy() >= SMALLEST
    camp, (group, names) = camp[ok], pd.factorize(label[ok])
    n, share = len(camp), coincide(camp, group)
    chance = np.mean([coincide(camp, rng.permutation(group)) for _ in range(REPS)])
    draws = rng.integers(0, n, (REPS, n))
    low, high = np.quantile([coincide(camp[a], group[a]) for a in draws], [0.025, 0.975])
    small = pd.Series(camp == int(camp.mean() < 0.5)).groupby(group).mean()
    return {
        "people": n,
        "groups": group.max() + 1,
        "coincide": share,
        "low": low,
        "high": high,
        "chance": chance,
        "adjusted": (share - chance) / (1 - chance),
        "larger_camp": max(camp.mean(), 1 - camp.mean()),
        "smaller_camp": " ".join(sorted(names[small > 0.5])),
    }


def europe(rng):
    for window, now in list(bench.windows("ep"))[:-1]:  # the last year is only used to test
        panel, _ = bench.frame(now)
        signed, count = reach.covotes(bench.concat(list(now.values())), panel)
        camp, second = side(reach.centred(signed, count))
        group = pd.Series(reach.groups(panel, window))
        found = compare(camp, group.where(~group.isin(LOOSE)), rng)
        yield {"dataset": "ep", "window": window, "label": "group"} | found | {"second": second}


def chile(rng):
    e = reach.chile_relations()
    e = e[e.sign != 0]
    ids = np.unique(e[["i", "j"]])
    use = ["aid", "period", "pole", "coalition"]
    labels = pd.read_csv(DATA_INTERIM / "chile_coalitions.csv", usecols=use)
    labels["year"] = labels.period.str[:4].astype(int)
    for start in (2014, 2018, 2022):
        part = e[e.year.between(start, start + 3)]
        i, j = np.searchsorted(ids, part.i), np.searchsorted(ids, part.j)
        signed, count = np.zeros((2, len(ids), len(ids)), np.float32)
        np.add.at(signed, (i, j), part.sign.to_numpy(np.float32))
        np.add.at(count, (i, j), 1)
        signed, count = signed + signed.T, count + count.T
        camp, second = side(reach.centred(signed, count))
        now = labels[labels.year.between(start, start + 3)]
        for name in ("pole", "coalition"):
            usual = now.dropna(subset=[name]).groupby("aid")[name].agg(lambda v: v.mode()[0])
            group = usual.reindex(ids).where(count.any(axis=0))
            row = {"dataset": "chile", "window": f"{start}-{start + 3}", "label": name}
            yield row | compare(camp, group.to_numpy(object), rng) | {"second": second}


def main():
    rng = np.random.default_rng(0)
    table = pd.DataFrame([*europe(rng), *chile(rng)])
    table.to_csv(reach.OUT / "camps.csv", index=False, float_format="%.4f")
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
