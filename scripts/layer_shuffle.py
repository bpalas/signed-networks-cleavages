"""What do real topics add over random ones? Several shuffles of the topic of each article.

python -m scripts.layer_shuffle chile un ep movielens derstandard
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import layer_models as models

SHUFFLES = 6
WORKERS = 3
# One linear and one tree model, with every feature. Nothing is chosen here.
CONFIGS = {
    "logistic": models.FAMILIES["logistic"]["features all"],
    "xgboost": models.FAMILIES["xgboost"]["depth 4, regularised"],
}


def score(job):
    """AUC of each cell with the real topics (seed 0) or with one random assignment."""
    name, seed = job
    change = ("topics", 1) if seed else None
    span = (54, 90) if name == "derstandard" else ()  # tests 2019S1, 2019S2 and 2020S1
    data = models.load(name, change, *span, seed=seed)
    rng = np.random.default_rng(8)
    rows = []
    for t in range(2, len(data)):
        window, test = data[t]
        for model, config in CONFIGS.items():
            s = models.fit(config, models.past(data, t), rng)(test)
            for target, g in test.groupby("target"):
                value = bench.auc(g.y.to_numpy(), s[g.index])
                rows.append((seed, window, target, model, value))
    return pd.DataFrame(rows, columns=["seed", "window", "target", "model", "auc"])


def main(names):
    for name in names or models.SCOPE:
        began = time.time()
        with ProcessPoolExecutor(WORKERS) as pool:
            cells = pd.concat(pool.map(score, [(name, s) for s in range(SHUFFLES + 1)]))
        runs = cells.groupby(["model", "seed"]).auc.mean().unstack()
        gain = runs[[0]].to_numpy() - runs[range(1, SHUFFLES + 1)]
        table = pd.DataFrame(
            {
                "real": runs[0],
                "random": runs[range(1, SHUFFLES + 1)].mean(axis=1),
                "gain": gain.mean(axis=1),
                "gain_min": gain.min(axis=1),
                "gain_max": gain.max(axis=1),
            }
        )
        table.to_csv(bench.OUT / f"{name}-topics.csv", float_format="%.4f")
        print(name, f"{time.time() - began:.0f} s\n", table.round(3).to_string(), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
