"""Does the reach of the division change over the years in DerStandard? Added after experiment 09.

Second design of the experiment, only for pairs without common neighbours. A year could look more
divided just because people voted more, so it is also measured with votes dropped at random until
every year has the same number of common votes per pair, in the training and in each test topic.

    python -m scripts.reach_years
"""

import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import reach, reach_core

YEARS = range(10)  # 2013 to 2022
LEVELS = (0.25, 1)
MODELS = ("axis", "tendency", "three")


def load(number):
    (_, now), (_, after) = reach.pair_of_windows("derstandard", number)
    panel, _ = bench.frame(now)
    now, after = ({k: v.take(np.isin(v.actor, panel)) for k, v in w.items()} for w in (now, after))
    return panel, now, after


def common_votes(votes, panel):
    """Mean number of common votes over all pairs of the panel."""
    return float(reach.covotes(votes, panel)[1].sum() / (len(panel) * (len(panel) - 1)))


def thin(votes, share, rng):
    return votes.take(rng.random(len(votes.actor)) < share)


def share_for(target, now):
    """Common votes fall with the square of the share of votes that is kept."""
    return min(1.0, float(np.sqrt(target / now)))


def amount(number):
    panel, now, after = load(number)
    tests = {k: common_votes(v, panel) for k, v in after.items()}
    return {"train": common_votes(bench.concat(list(now.values())), panel)} | tests


def year(job):
    """AUC among pairs of the periphery without common neighbours, with all votes or a fixed amount."""
    number, own, target = job
    panel, now, after = load(number)
    noise, n = reach.weights(panel), len(panel)
    never, rows = np.zeros((n, n), bool), []
    for kind in ("all", "equal"):
        rng = np.random.default_rng([33, number])
        share = {k: share_for(target[k], own[k]) if kind == "equal" else 1.0 for k in own}
        kept = {k: thin(v, share["train"], rng) for k, v in now.items()}
        for topic, test in after.items():
            train = bench.concat([v for k, v in kept.items() if k != topic])
            signed, count = reach.covotes(train, panel)
            y = np.sign(reach.covotes(thin(test, share[topic], rng), panel)[0])
            core = np.zeros(n, bool)
            core[rng.permutation(n)[: n // 2]] = True
            for level in LEVELS:
                size = round(np.sqrt(level * core.sum()))
                s, seen = reach_core.observe(signed, count, core, size, rng)
                found = {m: v for m, v in reach.scores(s, seen).items() if m in MODELS}
                active = ~core & (seen.sum(axis=0) > 0)
                got = reach.evaluate(found, never, seen @ seen, active, y, noise, rng)
                rows += [
                    (2013 + number, kind, topic, level, *r, b)
                    for r, b in zip(*got[:2], strict=True)
                    if r[0] == "0"
                ]
    return rows


def summarise(rows):
    names = ["year", "votes", "topic", "level", "bin", "what", "agree", "conflict", "auc", "draws"]
    d = pd.DataFrame(rows, columns=names)
    d["weight"] = reach.balance(d.agree, d.conflict)
    d = pd.concat([d.assign(topic="all"), d])
    out, by = [], ["topic", "votes", "what", "year"]
    for key, g in d.groupby(by):
        low, high = np.quantile(reach.pooled(np.stack(g.draws)), [0.025, 0.975])
        pairs = int((g.agree + g.conflict).sum())
        row = {"value": np.average(g.auc, weights=g.weight), "low": low, "high": high}
        row |= {"pairs": pairs, "conflict_share": g.conflict.sum() / pairs}
        out.append(dict(zip(by, key, strict=True)) | row)
    return pd.DataFrame(out)


def main():
    began = time.time()
    with ProcessPoolExecutor(4) as pool:  # about 1 GB each
        own = list(pool.map(amount, YEARS))
        target = pd.DataFrame(own).min().to_dict()
        parts = list(pool.map(year, [(n, own[n], target) for n in YEARS]))
    table = summarise([r for p in parts for r in p])
    table.to_csv(reach.OUT / "derstandard-years.csv", index=False, float_format="%.4f")
    print(pd.DataFrame(own, index=[2013 + n for n in YEARS]).round(1).to_string())
    for kind, g in table[table.topic == "all"].groupby("votes"):
        print(f"\n{kind} votes")
        print(g.pivot(index="year", columns="what", values=["value", "low", "high"]).round(3))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
