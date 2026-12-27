"""How far does one have to look to place a stranger? Added to experiment 09 after its results.

The same regularised matrix is read at two, three, five and nine steps and then as one global axis,
in the same cells of both designs. In `reach` the paths and the axis are normalised differently.
It also counts the pairs without common neighbours that a path of three steps already joins, and
measures what is left of those paths (`rest`) after taking out the part that already is the axis.

    python -m scripts.reach_steps
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import reach, reach_core

MODELS = ["tendency", "two", "three", "five", "nine", "axis", "rest"]
CONTRASTS = [
    ("axis", "tendency"),
    ("axis", "three"),
    ("axis", "five"),
    ("three", "tendency"),
    ("five", "tendency"),
    ("five", "three"),
]
DESIGNS = {"hidden": reach.transition, "core": reach_core.transition}


def scores(s, count):
    degree = np.abs(s).sum(axis=0)
    d = 1 / np.sqrt(degree + degree.mean())
    one = s * d[:, None] * d
    two = one @ one
    three = two @ one
    five = three @ two
    rate = s.sum(axis=0) / np.maximum(count.sum(axis=0), 1)
    axis = bench.spectral(s)
    value = np.trace(axis)  # leading eigenvalue, since its vector has unit length
    return {
        "tendency": rate[:, None] + rate,
        "two": two,
        "three": three,
        "five": five,
        "nine": five @ two @ two,
        "axis": axis,
        "rest": three - value**2 * axis,
    }


def strangers(count):
    """Pairs that never met and share no neighbour, and how many of them a three-step path joins."""
    linked = (count > 0).astype(np.float32)
    np.fill_diagonal(linked, 0)
    two = linked @ linked
    far = np.triu((linked == 0) & (two == 0), 1)
    active = linked.any(axis=0)
    far &= active[:, None] & active
    return int(far.sum()), int((far & (two @ linked > 0)).sum())


def run(job):
    design, name, number = job
    found = []

    def scorer(s, count):
        found.append(strangers(count))
        return scores(s, count)

    if name == "chile":
        rows, boot, _ = reach.chile(scorer)
    else:
        rows, boot, _ = DESIGNS[design]((name, number), scorer)
    return rows, boot, np.sum(found, axis=0)


def main(names):
    tables = []
    for name in names:
        for design in ("hidden",) if name == "chile" else DESIGNS:
            began = time.time()
            jobs = [(name, 0)] if name == "chile" else reach.jobs(name)
            with ProcessPoolExecutor(4) as pool:  # about 1 GB each in DerStandard
                parts = list(pool.map(run, [(design, *j) for j in jobs]))
            rows, boot = [r for p in parts for r in p[0]], [b for p in parts for b in p[1]]
            far, joined = np.sum([p[2] for p in parts], axis=0)
            table = reach.summarise(name, rows, boot, MODELS, CONTRASTS)
            row = {"what": "joined by three steps", "value": joined / far, "bin": "0", "pairs": far}
            table = pd.concat([table, pd.DataFrame([row])]).assign(dataset=name, design=design)
            tables.append(table)
            wide = table[table.what.isin(MODELS)].pivot(index="bin", columns="what", values="value")
            print(f"\n{name}, {design}: {time.time() - began:.0f} s, {joined / far:.3f} joined")
            print(wide.loc[[b for b in reach.BINS if b in wide.index], MODELS].round(3).to_string())
            gaps = table[table.what.str.contains(" - ") & table.bin.isin(["0", "10+"])]
            print(gaps[["bin", "what", "value", "low", "high"]].round(3).to_string(index=False))
            sys.stdout.flush()
    pd.concat(tables).to_csv(reach.OUT / "steps.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    main(sys.argv[1:] or ["un", "ep", "derstandard", "movielens", "chile"])
