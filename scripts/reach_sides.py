"""Who makes the jump of September 2015 in DerStandard? Added to experiment 09 after a review.

The jump of `reach_change` shrinks without the people who vote almost like somebody else. They could
be duplicated accounts, or people with a clear side. Here they are chosen only with the year before
the jump, so the jump does not choose them, in a panel of the same thousand people for two years.

- them: people who agree with somebody on more than 95 % of 50 or more divided comments. A comment is
  divided if it has two votes or more of each sign and a fifth of them in the minority.
- the clearest: as many people, those who most agree with one side and not with the other.
- sides, overlap, votes: what they are like. Duplicated accounts would vote on the same comments.
- step: the jump with everybody, without them, and without as many at random or for voting the most.
- pairs: one axis learned with everybody, judged apart for pairs with two, one or none of them. To
  leave them out also makes the axis worse, so this is the fair comparison.

    python -m scripts.reach_sides
"""

import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import reach
from scripts import reach_change as change

YEAR = 12  # months on each side of the jump


def divided(comment, sign):
    """Votes on comments with two or more of each sign and a fifth of them in the minority."""
    size, against = np.bincount(comment), np.bincount(comment, sign < 0)
    least = np.minimum(against, size - against)
    return ((least >= 2) & (least >= size / 5))[comment]


def common(m, panel):
    """Signed and total common votes in divided comments, common votes in all, and votes of each one."""
    size = np.diff(change.read(change.FOLDER, m, "offset"))
    voter = change.read(change.FOLDER, m, "voter")
    ok = np.isin(voter, panel)
    comment, who = np.repeat(np.arange(len(size)), size)[ok], voter[ok]
    sign = change.read(change.FOLDER, m, "sign")[ok]
    at = divided(comment, sign)
    signed, count = reach.covotes(bench.Votes(comment[at], who[at], sign[at], comment[at]), panel)
    every = reach.covotes(bench.Votes(comment, who, sign, comment), panel)[1]
    return signed, count, every, np.bincount(np.searchsorted(panel, who), minlength=len(panel))


def agreement(signed, count):
    return np.divide(signed, count, out=np.zeros_like(signed), where=count > 0) / 2 + 0.5


def alike(signed, count, least=50, share=0.95):
    """Pairs that vote almost the same in divided comments."""
    found = (count >= least) & (agreement(signed, count) > share)
    np.fill_diagonal(found, False)
    return found


def sides(signed, count, least=20):
    """Size of the two sides, and agreement inside and across them among pairs that met enough."""
    up = change.sides(signed, count)[0] > 0
    same, met = np.equal.outer(up, up), count >= least
    np.fill_diagonal(met, False)
    share = agreement(signed, count)
    return {
        "larger side": max(up.sum(), (~up).sum()),
        "smaller side": min(up.sum(), (~up).sum()),
        "agree inside": share[met & same].mean(),
        "agree across": share[met & ~same].mean(),
    }


def clearness(signed, count):
    """How much more each person agrees with one side than with the other."""
    up, others = change.sides(signed, count)[0] > 0, ~np.eye(len(count), dtype=bool)
    one, two = (
        (signed * others)[:, at].sum(axis=1) / np.maximum((count * others)[:, at].sum(axis=1), 1)
        for at in (up, ~up)
    )
    return np.abs(one - two)


def first(score, k):
    """The k people with the highest score."""
    chosen = np.zeros(len(score), dtype=bool)
    chosen[np.argsort(-score, kind="stable")[:k]] = True
    return chosen


def kinds(groups):
    """Masks of the pairs with two, one or none of the people of each group."""
    out = {}
    for name, g in groups.items():
        both, one = np.outer(g, g), np.not_equal.outer(g, g)
        out |= {f"two of {name}": both, f"one of {name}": one, f"none of {name}": ~both & ~one}
    return out


def by_pair(m, panel, masks):
    """The forecasts of `reach_change.month`, judged apart for each kind of pair."""
    signed, count = change.covotes([m], panel)
    noise, rows = reach.weights(panel), []
    core = np.random.default_rng([41, m]).permutation(len(panel)) < len(panel) // 2
    for k, topic in enumerate(change.TOPICS):
        rest = [i for i in range(len(change.TOPICS)) if i != k]
        train = signed[rest].sum(axis=0), count[rest].sum(axis=0)
        tests = {kind: np.sign(signed[k]) * mask for kind, mask in masks.items()}
        for level in change.LEVELS:
            found = change.cell(*train, core, level, tests, noise, [42, m, k])
            at = "month" + change.STEADY, change.month_name(m), topic, level, 0
            rows += [(*at, *r) for r in found]
    return rows


def jump(rows, part, limits, **more):
    """Size and date of the step, with the mean of the year before and the year after."""
    table, cells = change.table(rows)
    auc = table.pivot(index="train", columns="what", values="value")
    for row in change.dates(cells, np.random.default_rng(0), {"rise": limits}, change.STEADY):
        y = auc[row["what"]].to_numpy()
        yield row | {"part": part, "before": y[:YEAR].mean(), "after": y[YEAR:].mean()} | more


def main():
    began, limits = time.time(), change.AROUND["rise"]
    months = range(*limits)
    panel, _ = change.same_people([[m] for m in months])
    out = []
    with ProcessPoolExecutor(5) as pool:
        parts = list(pool.map(common, months, [panel] * len(months)))
        before, after = (
            [sum(x) for x in zip(*p, strict=True)] for p in (parts[:YEAR], parts[YEAR:])
        )
        pairs, votes = alike(*before[:2]), before[3]
        them = pairs.any(axis=0)
        clear = first(clearness(*before[:2]), them.sum())
        for name, (signed, count, *_) in (("before", before), ("after", after)):
            at = np.ix_(them, them)
            found = sides(signed[at], count[at])
            out += [{"part": f"sides {name}", "what": k, "value": v} for k, v in found.items()]
        overlap = (before[2] / (votes[:, None] + votes - before[2]))[np.triu(pairs)]
        for what, value in (("median", np.median(overlap)), ("largest", overlap.max())):
            out.append({"part": "overlap", "what": what, "value": value})
        groups = {"them": them, "the clearest": clear}
        for name, kept in groups.items():
            for what, at in ((name, kept), (f"all but {name}", ~kept)):
                out.append({"part": "votes", "what": what, "value": np.median(votes[at])})

        random = np.random.default_rng(5).permutation(len(panel)) < them.sum()
        left_out = {"everybody": them & False, "without them": them}
        left_out |= {"without as many at random": random}
        left_out |= {"without the most active": first(votes, them.sum())}
        for name, gone in left_out.items():
            found = pool.map(change.month, months, [panel[~gone]] * len(months))
            rows = [r for part in found for r in part]
            out += jump(rows, f"step, {name}", limits, people=int((~gone).sum()))

        masks = kinds(groups)
        found = pool.map(by_pair, months, [panel] * len(months), [masks] * len(months))
        rows = [r for part in found for r in part]
        for kind in masks:
            some = [r for r in rows if r[5] == kind]
            out += jump(some, f"pairs, {kind}", limits, people=len(panel))
    table = pd.DataFrame(out)
    table.to_csv(reach.OUT / "sides.csv", index=False, float_format="%.4f")
    print(table.round(3).to_string(index=False), f"\n{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
