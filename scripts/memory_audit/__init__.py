"""Retrospective sign prediction on the public Chilean thesis network."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from scripts.un_transfer import axis, side

ROOT = Path(__file__).resolve().parents[2]
THESIS = ROOT.parent / "signed-cleavage-chile"
OUT = ROOT / "docs/research/memory-audit"
PAIR = ["i", "j"]
TWO = ["pension_afp", "seguridad"]
WINDOWS = [(2014, 2018), (2018, 2022), (2014, 2022)]


def load(thesis=THESIS):
    """Check both public inputs. Bloc labels are used only in a descriptive comparison."""
    path = Path(thesis) / "data/mart/signed_network.parquet"
    labels = Path(thesis) / "results/actor_coalitions.csv"
    for file, digest in [
        (path, "75b6a8943efa39afcfea69e93ad926ca71c3815b8a91f08a66f9e5f2c437be35"),
        (labels, "8253d87cc1d824090e046b7b03f30abff6ba5128315af0cfd6d99069229b7f02"),
    ]:
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected public thesis snapshot: {file.name}")
    df = pd.read_parquet(path)
    if not (df.actor_1 < df.actor_2).all():
        raise ValueError("Expected canonical, non-self pairs")
    names = pd.Index(np.union1d(df.actor_1, df.actor_2))
    df["i"] = names.get_indexer(df.actor_1)
    df["j"] = names.get_indexer(df.actor_2)
    df["year"] = df.semester.str[:4].astype(int)
    df["net"] = df.n_pos - df.n_neg
    bloc = pd.read_csv(labels).set_index("actor").bloque.reindex(names)
    return df[df.year.between(2014, 2025)], bloc.map({"izq": 1, "der": -1}).to_numpy()


def edges(df):
    net = df.groupby(PAIR).net.sum()
    return np.sign(net[net != 0]).rename("sign").reset_index()


def graph(train, n):
    g = csr_matrix((train.sign.astype(float), (train.i, train.j)), shape=(n, n))
    return g + g.T


def fit(train, n):
    g = graph(train, n)
    degree = g.getnnz(axis=1)
    positive = (g > 0).getnnz(axis=1)
    ids = np.flatnonzero(degree >= 5)
    z = side(axis(g[ids][:, ids].toarray()))
    valid = z != 0
    ids, z = ids[valid], z[valid]
    strata = 5 * np.digitize(degree[ids], [10, 20, 40]) + np.minimum(
        4, 5 * positive[ids] // degree[ids]
    )
    tendency = positive[ids] / degree[ids] - (train.sign > 0).mean()
    return pd.DataFrame({"z": z, "strata": strata, "tendency": tendency}, index=ids), g


def ba(pred, y):
    """Balanced accuracy for ±1 predictions. A zero prediction earns half credit."""
    if not ((y == 1).any() and (y == -1).any()):
        return np.nan
    return 0.5 + 0.25 * (pred[y == 1].mean() - pred[y == -1].mean())


def training(df, start):
    return edges(df[df.year.between(start, start + 3) & ~df.macro_topic.isin(TWO)])


def candidates(df, end, topic):
    """Exclude pairs ever reported before evaluation, even in held topics or tied rows."""
    target = edges(df[df.year.between(end, end + 3) & (df.macro_topic == topic)])
    seen = pd.MultiIndex.from_frame(df.loc[df.year < end, PAIR]).unique()
    old = pd.MultiIndex.from_frame(target[PAIR]).isin(seen)
    return target[~old], len(target)


def predict(test, panel, g):
    """Score identical actors for all methods. Common neighbors include off-panel actors."""
    result = test[test.i.isin(panel.index) & test.j.isin(panel.index)].copy()
    i, j = result.i.to_numpy(), result.j.to_numpy()
    shared = g[i].multiply(g[j])
    result["axis"] = panel.z.loc[i].to_numpy() * panel.z.loc[j].to_numpy()
    rate = panel.tendency.loc[i].to_numpy() + panel.tendency.loc[j].to_numpy()
    result["rate"] = np.where(rate >= 0, 1, -1)
    result["triad"] = np.sign(shared.sum(axis=1).A1)
    result["common"] = shared.getnnz(axis=1) > 0
    return result
