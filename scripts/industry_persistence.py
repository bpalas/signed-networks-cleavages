"""Processing sensitivity of signed transfer across disjoint FF49 monthly samples."""

import numpy as np
import pandas as pd
from signed_roles.builders.finance import read_french_daily, remove_market_mode
from signed_roles.sources import fetch, sha256

from scripts.continuity_audit import YEARS, similarity
from scripts.un_transfer import axis, side

URL = (
    "https://raw.githubusercontent.com/we72028-jpg/rcse-residual-spectral-entropy-replication/"
    "645c8791211d63d1d5123a8ebc849ab74c133537/results_final/raw/49_Industry_Portfolios_daily_CSV.zip"
)
DIGEST = "b973aa0535bee25b2b6af2c304a3e57aa5e1d83903729d1a89a6ec4968dc36d0"


def network(x, residual):
    r = remove_market_mode(x) if residual else x
    a = np.corrcoef(r.T)
    np.fill_diagonal(a, 0)
    return a


def transfer(x, a):
    i, j = np.triu_indices(len(x), 1)
    truth = np.sign(a[i, j])
    z = side(x)
    pred = z[i] * z[j]
    if not np.any(truth > 0) or not np.any(truth < 0):
        return np.nan
    return np.mean([np.mean((1 + k * pred[truth == k]) / 2) for k in [1, -1]])


def source():
    path = fetch(
        URL, "finance", "ff49-202603.zip", "Kenneth French via archived copy, research only"
    )
    if sha256(path) != DIGEST:
        raise ValueError("Unexpected FF49 archive")
    value, equal = [read_french_daily(path, i).loc["1995":"2019"] for i in (0, 1)]
    if not value.index.equals(equal.index) or not value.columns.equals(equal.columns):
        raise ValueError("Inconsistent industry panel")
    return value, equal


def evaluate():
    value, equal = source()
    for residual in [False, True]:
        for parity in [0, 1]:
            prev = None
            for year in YEARS:
                dates = value.index
                within = (dates.year >= year) & (dates.year < year + 5)
                train = value.loc[within & (dates.month % 2 == parity)].to_numpy()
                test = equal.loc[within & (dates.month % 2 != parity)].to_numpy()
                a, b = network(train, residual), network(test, residual)
                x, y = axis(a), axis(b)
                yield {
                    "year": year,
                    "residual": residual,
                    "train_even": parity == 0,
                    "n_train": len(train),
                    "n_test": len(test),
                    "small": min((x > 0).sum(), (x < 0).sum()),
                    "negative": (b < 0).sum() / (len(b) * (len(b) - 1)),
                    "transfer": transfer(x, b),
                    "cross_axis": similarity(x, y),
                    "continuity": similarity(prev, x) if prev is not None else np.nan,
                    "binary": similarity(side(prev), side(x)) if prev is not None else np.nan,
                }
                prev = x


if __name__ == "__main__":
    print(pd.DataFrame(evaluate()).to_csv(index=False, float_format="%.6f"), end="")
