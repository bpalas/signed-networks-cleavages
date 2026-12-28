"""Second design of experiment 09: does a division known from a core reach a barely known periphery?

Rules in docs/research/experiments/09-reach/protocol.md. Half of the panel is the core and keeps every
training vote, except those of the test topic. The relations of the other half are hidden, except a
few single encounters with members of the core. Only pairs of the periphery are evaluated, and none
of them was ever observed together.

    python -m scripts.reach_core un ep movielens
    python -m scripts.reach_core derstandard
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import reach

LEVELS = (0.25, 1, 4, 15)  # mean common neighbours of two peripheral actors
CAP = 2_000  # evaluated pairs per bin and cell


def observe(signed, count, core, size, rng):
    """Centred relations and a mask of what is observed, one unit of evidence per relation.

    One random common vote agrees with the share of common votes in which the pair agreed, so the
    encounter is drawn from the totals. `size` gives the relations of each peripheral actor.
    """
    n = len(count)
    inside = np.outer(core, core) & (count > 0)
    seen = inside.astype(np.float32)
    mean = np.divide(signed, count, out=np.zeros_like(signed), where=count > 0)
    value = np.where(inside, mean, 0).astype(np.float32)
    rest, middle = np.flatnonzero(~core), np.flatnonzero(core)
    ready = count[np.ix_(rest, middle)] > 0
    order = np.argsort(np.where(ready, rng.random(ready.shape), 2), axis=1)[:, :size]
    row = np.repeat(np.arange(len(rest)), order.shape[1])
    order = order.ravel()
    ok = ready[row, order]
    a, b = rest[row[ok]], middle[order[ok]]
    agree = rng.random(len(a)) < (1 + mean[a, b]) / 2
    value[a, b] = value[b, a] = np.where(agree, 1, -1)
    seen[a, b] = seen[b, a] = 1
    level = value[inside].mean() if inside.any() else 0
    assert seen[np.ix_(rest, rest)].sum() == 0 and len(seen) == n
    return value - level * seen, seen


def transition(job, scorer=reach.scores):
    """Every topic, draw and level of one pair of consecutive windows."""
    name, number = job
    (window, now), (_, after) = reach.pair_of_windows(name, number)
    rng = np.random.default_rng([32, number])
    panel, _ = bench.frame(now)
    noise = reach.weights(panel)
    group = reach.groups(panel, window) if name == "ep" else None
    never = np.zeros((len(panel), len(panel)), bool)
    rows, boot, kept = [], [], []
    for topic, test in after.items():
        rest = [v for k, v in now.items() if k != topic]
        if not rest:
            continue
        train = bench.concat(rest)
        signed, count = reach.covotes(train.take(np.isin(train.actor, panel)), panel)
        y = np.sign(reach.covotes(test, panel)[0])
        if min((y > 0).sum(), (y < 0).sum()) < 20:
            continue
        for draw in range(reach.DRAWS[name]):
            core = np.zeros(len(panel), bool)
            core[rng.permutation(len(panel))[: len(panel) // 2]] = True
            for level in LEVELS:
                size = max(1, round(np.sqrt(level * core.sum())))
                s, seen = observe(signed, count, core, size, rng)
                same = {}
                if group is not None:
                    same = {"same": (group[:, None] == group).astype(float)}
                    same["block"] = reach.by_blocks(s, seen, group)
                active = ~core & (seen.sum(axis=0) > 0)
                out = reach.evaluate(
                    scorer(s, seen),
                    never,
                    seen @ seen,
                    active,
                    y,
                    noise,
                    rng,
                    same,
                    CAP,
                )
                key = (window, topic, draw, level)
                rows += [key + r for r in out[0]]
                boot += out[1]
                kept += [
                    k.assign(window=number, topic=topic, draw=draw, level=level) for k in out[2]
                ]
    for k in kept:
        k["i"], k["j"] = panel[k.i], panel[k.j]
    return rows, boot, pd.concat(kept) if kept else None


def main(names):
    for name in names:
        began = time.time()
        with ProcessPoolExecutor(4 if name == "derstandard" else 6) as pool:
            parts = list(pool.map(transition, reach.jobs(name)))
        reach.publish(name, parts, "core", began)


if __name__ == "__main__":
    main(sys.argv[1:])
