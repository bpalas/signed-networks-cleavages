"""Do topics align in DerStandard with the same people throughout? Exploratory check.

Fixed panel: the people with the most votes in their least active half-year of 2013-2022. The
panel is conditioned on staying active, so it does not describe the forum.
"""

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts.derstandard_01c_data import TOPICS, read

FOLDER = bench.DATA_INTERIM / "derstandard/01c"
POLITICAL = ["inland", "international", "panorama", "wirtschaft"]
SIZE, BUDGET, DRAWS, WIDTH = 1000, 40_000, 5, 6


def panel():
    counts = np.zeros((120 // WIDTH, 0), int)
    for m in range(120):
        c = np.bincount(read(FOLDER, m, "voter"))
        counts = np.pad(counts, ((0, 0), (0, max(0, len(c) - counts.shape[1]))))
        counts[m // WIDTH, : len(c)] += c
    least = counts.min(axis=0)
    chosen = np.sort(np.argsort(-least, kind="stable")[:SIZE])
    return chosen, least[chosen].min()


def window(start, people):
    """Votes of the panel by topic, on comments of articles opened inside the window."""
    parts = {k: [] for k in TOPICS}
    base = 0
    member = np.zeros(people[-1] + 1, bool)
    member[people] = True
    for m in range(start, start + WIDTH):
        size, voter = np.diff(read(FOLDER, m, "offset")), read(FOLDER, m, "voter")
        fresh = read(FOLDER, m, "first") >= start
        ok = (voter <= people[-1]) & member[np.minimum(voter, people[-1])] & np.repeat(fresh, size)
        comment = np.repeat(np.arange(len(size), dtype=np.int32), size)[ok]
        voter, sign = voter[ok], read(FOLDER, m, "sign")[ok]
        article, topic = read(FOLDER, m, "article"), read(FOLDER, m, "topic")[comment]
        for k, name in enumerate(TOPICS):
            c = comment[topic == k]
            here = topic == k
            parts[name].append(bench.Votes(c + base, voter[here], sign[here], article[c]))
        base += len(size)
    return {k: bench.concat(p) for k, p in parts.items()}


def main():
    rng = np.random.default_rng(7)
    people, least = panel()
    print(f"{len(people)} people, at least {least} votes in every half-year", flush=True)
    upper = np.triu_indices(len(people), 1)
    rows, now = [], None
    for start in range(0, 120, WIDTH):
        after = window(start, people)
        if now:
            inside = {
                k: bench.replace(v, group=pd.factorize(v.group)[0])
                for k, v in now.items()
                if len(v)
            }
            ready = [k for k in POLITICAL if len(inside[k]) >= BUDGET]

            def axis(names, inside=inside):
                part = [bench.sample(inside[k], BUDGET // len(names), rng) for k in names]
                x = bench.table(bench.concat(part), people)
                return bench.spectral(bench.similarity(x, True))[upper]

            for k in ready:
                y = np.sign(bench.gram(bench.table(after[k], people))[upper])
                at = np.flatnonzero(y)
                rest = [j for j in ready if j != k]
                for kind, names in (("own", [k]), ("rest", rest)):
                    values = [bench.auc(y[at], axis(names)[at]) for _ in range(DRAWS)]
                    label = f"{2013 + start // 12}S{start % 12 // WIDTH + 1}"
                    rows.append((label, k, kind, len(at), np.mean(values), np.std(values)))
        now = after
    table = pd.DataFrame(rows, columns=["window", "target", "source", "pairs", "auc", "sd_draws"])
    table.to_csv(bench.OUT / "derstandard-panel.csv", index=False, float_format="%.4f")
    print(table.pivot_table(index="window", columns="source", values="auc").round(3).to_string())


if __name__ == "__main__":
    main()
