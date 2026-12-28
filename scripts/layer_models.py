"""Quick comparison of classifiers on pair features that treat topics as layers.

Exploratory. Every feature comes from window t and every label from window t + 1. The early
transitions choose one configuration per family. Later ones refit it on the two previous
transitions, with a threshold taken from the last of them. No test window chooses anything.

    python -m scripts.layer_models derstandard un ep movielens chile
"""

import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2
from scipy.sparse.linalg import eigsh
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from scripts import layer_bench as bench

SCOPE = {"derstandard": "new", "chile": "new", "un": "all", "ep": "all", "movielens": "all"}
GROUPS = 6  # clusters for the block features, fixed beforehand
ROWS = 40_000  # training pairs per fit
CELL = 20_000  # evaluated pairs per cell
WORKERS = 4  # about 1 GB each for DerStandard
BASE = ["past", "tendency", "neighbours"]
LAYER = ["own", "others", "own_past", "own_neighbours", "layers_same", "layers_spread"]
CLUSTER = ["camp", "cluster", "block", "own_block"]
ACTOR = ["activity", "activity_gap", "rate_gap"]
FEATURES = [*BASE, "all", "rank5", *LAYER, *CLUSTER, *ACTOR]
SETS = {
    "base": BASE,
    "base+axis": [*BASE, "all", "rank5"],
    "base+clusters": [*BASE, *CLUSTER],
    "base+layers": [*BASE, *LAYER],
    "all": FEATURES,
}


# ---------------------------------------------------------------- perturbations


def perturb(now, kind, level, centre, rng):
    """Damage the votes that feed the features. Labels of the next window stay intact."""
    if kind == "topics":
        # Same articles and layer sizes, random topic: what layers add beyond any partition.
        names = list(now)
        votes = bench.concat([now[k] for k in names])
        old = np.repeat(np.arange(len(names)), [len(now[k]) for k in names])
        group, first = np.unique(votes.group, return_index=True)
        new = rng.permutation(old[first])[np.searchsorted(group, votes.group)]
        return {k: votes.take(new == n) for n, k in enumerate(names) if (new == n).any()}
    out = {}
    for k, v in now.items():
        if centre:
            hit = rng.random(len(v)) < level
        else:  # An edge is an item with two votes, so both ends change together.
            items, first, inverse = np.unique(v.item, return_index=True, return_inverse=True)
            chosen = rng.random(len(items)) < level
            hit = chosen[inverse]
            if kind == "flip":
                hit = np.zeros(len(v), bool)
                hit[first[chosen]] = True
        if kind == "flip":
            out[k] = bench.replace(v, sign=np.where(hit, -v.sign, v.sign))
        else:
            out[k] = v.take(~hit)
    return out


# ---------------------------------------------------------------- pair features


def clusters(total, rng):
    """Groups of similar actors from five regularised eigenvectors."""
    degree = np.abs(total).sum(axis=0)
    d = 1 / np.sqrt(degree + degree.mean())
    values, vectors = eigsh(total * d[:, None] * d, k=5, which="LA", v0=np.ones(len(total)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return kmeans2(vectors * np.sqrt(np.maximum(values, 0)), GROUPS, minit="++", rng=rng)[1]


def blocks(s, group):
    """Net past agreement between the groups of each pair, leaving the pair itself out."""
    one = np.eye(GROUPS, dtype=np.float32)[group]
    net, size = (one.T @ m @ one for m in (s, np.abs(s)))
    # Every inner pair appears twice in the diagonal blocks.
    times = 1 + (group[:, None] == group)
    net, size = net[group][:, group] - times * s, size[group][:, group] - times * np.abs(s)
    return net / np.maximum(size, 1e-6)


def extras(w, rng):
    """Alignment across layers, clusters and activity, over every panel pair."""
    i, j = w.upper
    axes = [bench.spectral(s)[w.upper] for s in w.sims.values()]
    group = clusters(w.total, rng)
    size = np.log1p(np.abs(w.total).sum(axis=0))
    out = {
        "layers_same": np.mean([np.sign(a) for a in axes], axis=0),
        "layers_spread": np.std([bench.scale(a, slice(None)) for a in axes], axis=0),
        "camp": np.sign(w.shared["all"]),
        "cluster": (group[i] == group[j]).astype(np.float32),
        "block": blocks(w.total, group)[w.upper],
        "activity": size[i] + size[j],
        "activity_gap": np.abs(size[i] - size[j]),
        "rate_gap": np.abs(w.rate[i] - w.rate[j]),
    }
    return {k: v.astype(np.float32) for k, v in out.items()}, group


def pairs(now, after, options, rng, scope, known=None):
    """One row per pair and layer: features, sign, layer and actors."""
    w = bench.learn(now, limit=options["limit"], centre=options["centre"], rng=rng, known=known)
    # A separate stream, so that a perturbation is evaluated on the same pairs.
    rng, pick = np.random.default_rng(4), np.random.default_rng(5)
    more, group = extras(w, rng)
    parts = []
    for k, votes in after.items():
        found = bench.targets(w, votes, pick, 100, 10 * CELL) if k in w.sims else None
        if not found:
            continue
        y, at, _ = found
        keep = ~w.seen[at] if scope == "new" else np.ones(len(at), bool)
        y, at = y[keep], at[keep]
        if min((y > 0).sum(), (y < 0).sum()) < 100:
            continue
        if len(at) > CELL:
            some = np.sort(pick.choice(len(at), CELL, replace=False))
            y, at = y[some], at[some]
        own = bench.layer_scores(w, k)
        own["own_block"] = blocks(w.sims[k], group)[w.upper].astype(np.float32)
        scores = w.shared | more | own
        x = pd.DataFrame({n: scores[n][at] for n in FEATURES})
        parts.append(x.assign(y=y, target=k, i=w.upper[0][at], j=w.upper[1][at]))
    return pd.concat(parts, ignore_index=True) if parts else None


def load(name, change=None, first=0, last=120, seed=0):
    """Pair tables of every transition, with an optional perturbation of the source votes."""
    options = bench.DATASETS[name][1]
    rng = np.random.default_rng([11 + first, seed])
    source = bench.derstandard(first, last) if name == "derstandard" else bench.windows(name)
    now, out = None, []
    for window, after in source:
        if now:
            votes = perturb(now, *change, options["centre"], rng) if change else now
            part = pairs(votes, after, options, rng, SCOPE[name], bench.frame(now))
            if part is not None:
                out.append((window, part))
        now = after
    return out


# ---------------------------------------------------------------- classifiers


def scaled(model):
    return make_pipeline(StandardScaler(), model)


def boost(**kwargs):
    base = {"tree_method": "hist", "n_jobs": 3, "random_state": 0, "learning_rate": 0.1}
    return XGBClassifier(**(base | kwargs))


def net(*layers, **kwargs):
    base = {"batch_size": 512, "max_iter": 15, "random_state": 0, "learning_rate_init": 2e-3}
    return scaled(MLPClassifier(layers, **(base | kwargs)))


# Agreement cannot become less likely when a similarity score grows.
RISING = {f: 1 for f in ("past", "neighbours", "all", "rank5", "own", "others", "block")}
FAMILIES = {
    "logistic": {
        f"features {s}": (lambda: scaled(LogisticRegression(max_iter=300)), s) for s in SETS
    },
    "forest": {
        f"leaf {n}": (
            lambda n=n: ExtraTreesClassifier(100, min_samples_leaf=n, n_jobs=3, random_state=0),
            "all",
        )
        for n in (20, 100)
    },
    "xgboost": {
        "depth 3": (lambda: boost(n_estimators=150, max_depth=3), "all"),
        "depth 6": (lambda: boost(n_estimators=150, max_depth=6), "all"),
        "depth 4, regularised": (
            lambda: boost(
                n_estimators=250,
                max_depth=4,
                learning_rate=0.05,
                min_child_weight=50,
                subsample=0.7,
                colsample_bytree=0.6,
                reg_lambda=10,
            ),
            "all",
        ),
        "depth 4, monotone": (
            lambda: boost(
                n_estimators=150, max_depth=4, min_child_weight=20, monotone_constraints=RISING
            ),
            "all",
        ),
    },
    "network": {
        "16": (lambda: net(16), "all"),
        "64-32": (lambda: net(64, 32), "all"),
        "64-32, regularised": (lambda: net(64, 32, alpha=1.0), "all"),
        "32 tanh": (lambda: net(32, activation="tanh", alpha=0.1), "all"),
    },
}


def fit(config, train, rng, rows=ROWS):
    make, columns = config
    if len(train) > rows:
        train = train.iloc[rng.choice(len(train), rows, replace=False)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        model = make().fit(train[SETS[columns]], train.y > 0)
    return lambda part: model.predict_proba(part[SETS[columns]])[:, 1]


def cell_auc(part, score):
    """Mean AUC over layers, so that a large layer does not decide."""
    return np.mean([bench.auc(g.y.to_numpy(), score[g.index]) for _, g in part.groupby("target")])


def folds(data):
    return 3 if len(data) >= 12 else 1


def past(data, t):
    return pd.concat([p for _, p in data[max(0, t - 2) : t]], ignore_index=True)


def choose(data):
    """Validation AUC of every configuration in the early transitions."""
    rng = np.random.default_rng(1)
    rows = []
    for family, configs in FAMILIES.items():
        for name, config in configs.items():
            began = time.time()
            values = [
                cell_auc(data[t][1], fit(config, past(data, t), rng)(data[t][1]))
                for t in range(1, 1 + folds(data))
            ]
            took = (time.time() - began) / len(values)
            rows.append((family, name, np.mean(values), took))
    table = pd.DataFrame(rows, columns=["family", "config", "validation_auc", "seconds"])
    best = table.loc[table.groupby("family").validation_auc.idxmax()].set_index("family").config
    return table, {f: FAMILIES[f][best[f]] for f in FAMILIES}, best


def forecasts(data, models, first):
    """Scores and thresholds of each test transition. The blend averages the four families.

    A threshold comes from the model fitted one step earlier, on the window that it had not seen.
    """
    rng = np.random.default_rng(2)
    held = None
    for t in range(first - 1, len(data)):
        window, test = data[t]
        scores = {name: fit(c, past(data, t), rng)(test) for name, c in models.items()}
        scores["blend"] = np.mean([scores[n] for n in FAMILIES], axis=0)
        if held:
            before = data[t - 1][1].y.to_numpy()
            yield window, test, scores, {n: bench.best_cut(before, held[n]) for n in scores}
        held = scores


def evaluate(data, models, first, reps=100):
    """Metrics by layer, apart for pairs inside a camp or cluster and between them."""
    rng = np.random.default_rng(3)
    rows, boot = [], []
    for window, test, scores, cuts in forecasts(data, models, first):
        noise = rng.exponential(size=(reps, bench.PANEL))
        for target, g in test.groupby("target"):
            y, draws = g.y.to_numpy(), {}
            some = rng.permutation(len(g))[:10_000]
            weight = noise[:, g.i.to_numpy()[some]] * noise[:, g.j.to_numpy()[some]]
            parts = {
                "every pair": np.ones(len(g), bool),
                "same camp": g.camp.to_numpy() > 0,
                "other camp": g.camp.to_numpy() < 0,
                "same cluster": g.cluster.to_numpy() > 0,
                "other cluster": g.cluster.to_numpy() == 0,
            }
            for model, cut in cuts.items():
                s = scores[model][g.index]
                draws[model] = bench.auc(y[some], s[some], weight)
                for part, m in parts.items():
                    if min((y[m] > 0).sum(), (y[m] < 0).sum()) < 30:
                        continue
                    row = {"window": window, "target": target, "part": part, "model": model}
                    row |= {"pairs": int(m.sum()), "share": m.mean()}
                    row |= {"conflict_share": (y[m] < 0).mean(), "auc": bench.auc(y[m], s[m])}
                    row |= {"ap_conflict": bench.average_precision(y[m], s[m])}
                    rows.append(row | bench.report(*bench.confusion(y[m], s[m], cut)))
            boot.append(draws)
    out = pd.DataFrame(rows)
    keys = ["part", "model"]
    values = out.select_dtypes("number").columns.drop("pairs")
    table = out.groupby(keys, sort=False)[values].mean().reset_index()
    table["cells"] = out.groupby(keys, sort=False).size().to_numpy()
    mean = {m: np.mean([d[m] for d in boot], axis=0) for m in boot[0]}
    for m, v in mean.items():
        at = (table.model == m) & (table.part == "every pair")
        for key, x in (("auc", v), ("gain", v - mean["base"])):
            table.loc[at, [key + "_low", key + "_high"]] = np.quantile(x, [0.025, 0.975])
    return table


CHANGES = {
    "none": None,
    "flip 10 %": ("flip", 0.1),
    "flip 20 %": ("flip", 0.2),
    "flip 30 %": ("flip", 0.3),
    "drop 50 %": ("drop", 0.5),
    "drop 80 %": ("drop", 0.8),
    "random topics": ("topics", 1),
}


def damage(job):
    """AUC of the frozen configurations when the votes of the training window are damaged."""
    name, change, best = job
    # For DerStandard, three test half-years: 2019S1, 2019S2 and 2020S1.
    data = load(name, CHANGES[change], *((54, 90) if name == "derstandard" else ()))
    models = {f: FAMILIES[f][c] for f, c in best.items()} | {"base": BASELINE}
    rng = np.random.default_rng(6)
    rows = [
        (model, cell_auc(data[t][1], fit(config, past(data, t), rng, ROWS // 2)(data[t][1])))
        for t in range(2, len(data))
        for model, config in models.items()
    ]
    table = pd.DataFrame(rows, columns=["model", "auc"]).groupby("model").auc.mean()
    return table.rename(change)


BASELINE = FAMILIES["logistic"]["features base"]


def block(first):
    return load("derstandard", None, first, min(first + 36, 120))


def table_of(name):
    """Clean pair tables. DerStandard runs in three blocks that share one window."""
    if name != "derstandard":
        return load(name)
    with ProcessPoolExecutor(WORKERS) as pool:
        return [t for part in pool.map(block, range(0, 120, 30)) for t in part]


def main(names):
    bench.OUT.mkdir(parents=True, exist_ok=True)
    for name in names or SCOPE:
        began = time.time()
        data = table_of(name)
        loaded = time.time() - began
        validation, models, best = choose(data)
        chosen = time.time() - began
        # The sets of features are compared with one model, the logistic regression.
        sets = {f"logistic {s}": FAMILIES["logistic"][f"features {s}"] for s in list(SETS)[1:]}
        result = evaluate(data, models | {"base": BASELINE} | sets, folds(data) + 1)
        tested = time.time() - began
        for key, table in (("validation", validation), ("classifiers", result)):
            table.to_csv(bench.OUT / f"{name}-{key}.csv", index=False, float_format="%.4f")
        jobs = [(name, change, best.to_dict()) for change in CHANGES]
        with ProcessPoolExecutor(WORKERS) as pool:
            noise = pd.concat(pool.map(damage, jobs), axis=1)
        noise.to_csv(bench.OUT / f"{name}-perturbed.csv", float_format="%.4f")
        steps = f"{loaded:.0f} load, {chosen:.0f} choose, {tested:.0f} test"
        print(f"{name}: {len(data)} transitions, {time.time() - began:.0f} s ({steps})", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
