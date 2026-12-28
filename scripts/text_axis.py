"""Does the text of a new issue tell which division it will activate?

Exploratory trial. The axes of the actors and the link from text to axes come from past votes.
A new item only provides its text. Rules fixed before looking at any score:

- Metric: AUC of agreement over the pairs of actors inside each contested test item, averaged over
  items. The polarity of an item is never needed and items with more conflict get no advantage.
- Main contrast: `text` minus `global`, the same latent model with one mean weighting for every item.
- `novel` items have no near copy (TF-IDF cosine below 0.5) in the training texts, because the UN
  votes on some resolutions every year. `unseen` removes the whole topic of the item from training.
- Intervals resample blocks of year and topic. `placebo` shuffles the texts of the training items.
- Votes of the European Parliament since June 2024 are left untouched for a later confirmation.

    .venv-clustering/bin/python -m scripts.text_axis embed   # GPU, sentence embeddings
    .venv/bin/python -m scripts.text_axis run
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

RANK = 6  # latent dimensions
NEAR = 0.5  # TF-IDF cosine of a near copy
MINORITY = 0.05
ALPHAS = np.logspace(-2, 3, 11)
MODEL = "intfloat/multilingual-e5-small"
# Years of training before each test year.
SETUP = {"un": (range(1990, 2020), 10), "ep": (range(2021, 2025), 2)}


def folder():
    from signed_roles.paths import DATA_INTERIM

    path = DATA_INTERIM / "text_axis"
    path.mkdir(parents=True, exist_ok=True)
    return path


def prepare(name):
    """Contested items with text and a matrix of votes, items by actors."""
    from scripts import panel_sources

    file = folder() / f"{name}-items.parquet"
    if not file.exists():
        events, votes = getattr(panel_sources, name)()
        votes = votes[votes.choice.isin([-1, 1])]
        matrix = votes.pivot_table(index="event", columns="actor", values="choice", fill_value=0)
        up, down = (matrix > 0).sum(axis=1), (matrix < 0).sum(axis=1)
        matrix = matrix[np.minimum(up, down) / (up + down) >= MINORITY]
        items = events.loc[events.index.intersection(matrix.index)]
        items = items[items.text.str.len() > 5].sort_values("date", kind="stable")
        matrix.loc[items.index].astype(np.int8).to_parquet(folder() / f"{name}-votes.parquet")
        items.to_parquet(file)
    items = pd.read_parquet(file)
    votes = pd.read_parquet(folder() / f"{name}-votes.parquet").to_numpy(np.float32)
    return items.assign(year=items.date.astype(str).str[:4].astype(int)), votes


def embed():
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL)
    for name in SETUP:
        items = pd.read_parquet(folder() / f"{name}-items.parquet")
        text = ["query: " + t for t in items.text]
        np.save(folder() / f"{name}-e5.npy", model.encode(text, normalize_embeddings=True))
        print(name, len(items))


# ---------------------------------------------------------------- latent model


def centred(votes):
    """Votes minus the mean of the item, with unit norm. Absent actors stay at zero."""
    there = votes != 0
    mean = votes.sum(axis=1, keepdims=True) / there.sum(axis=1, keepdims=True)
    out = np.where(there, votes - mean, 0)
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def activation(z, basis):
    """Outer product of the projections of each item: which axes it activates, sign free."""
    b = z @ basis
    return (b[:, :, None] * b[:, None, :]).reshape(len(b), -1)


def ridge(x, y, alpha):
    mean, base = x.mean(axis=0), y.mean(axis=0)
    x = x - mean
    k = x @ x.T
    dual = np.linalg.solve(k + alpha * np.eye(len(x)), y - base)
    return lambda new: base + (new - mean) @ x.T @ dual


def tuned(x, y):
    """Ridge with the penalty that best predicts the last fifth of the training items."""
    cut = int(0.8 * len(x))
    loss = [((ridge(x[:cut], y[:cut], a)(x[cut:]) - y[cut:]) ** 2).mean() for a in ALPHAS]
    return ridge(x, y, ALPHAS[int(np.argmin(loss))])


def pair_auc(votes, score):
    """AUC of agreement among the pairs of actors present in one item."""
    from scipy.stats import rankdata

    at = np.flatnonzero(votes)
    i, j = np.triu_indices(len(at), 1)
    same = votes[at[i]] == votes[at[j]]
    rank = rankdata(score[at[i], at[j]])
    n, m = same.sum(), (~same).sum()
    return (rank[same].sum() - n * (n + 1) / 2) / (n * m)


def year_scores(job):
    from sklearn.feature_extraction.text import TfidfVectorizer

    name, year, seed = job
    items, votes = prepare(name)
    e5 = np.load(folder() / f"{name}-e5.npy")
    back = SETUP[name][1]
    old = np.flatnonzero(items.year.between(year - back, year - 1))
    new = np.flatnonzero(items.year == year)
    if len(old) < 40 or not len(new):
        return []
    rng = np.random.default_rng([seed, year])
    panel = (votes[old] != 0).mean(axis=0) >= 0.3
    votes = votes[:, panel]
    z = centred(votes[old])
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(items.text.iloc[old])
    words = vectorizer.transform(items.text)
    near = (words[new] @ words[old].T).max(axis=1).toarray().ravel()
    topic = items.topic.to_numpy()
    # E5 vectors share a large common part. Centring happens inside the ridge.
    x = {"text": e5, "words": words.toarray().astype(np.float32)}
    basis = np.linalg.svd(z, full_matrices=False)[2][:RANK].T
    y = activation(z, basis)
    past = z.T @ z
    rows = []
    cache = {}
    for t in new:
        v = votes[t]
        if min((v > 0).sum(), (v < 0).sum()) < 3:
            continue
        for scope in ("seen", "unseen"):
            keep = np.ones(len(old), bool) if scope == "seen" else topic[old] != topic[t]
            if keep.sum() < 30:
                continue
            key = (scope, topic[t])
            if key not in cache:
                # Without the topic, the axes themselves are learnt again.
                b = (
                    basis
                    if scope == "seen"
                    else np.linalg.svd(z[keep], full_matrices=False)[2][:RANK].T
                )
                yy = y if scope == "seen" else activation(z[keep], b)
                fits = {k: tuned(f[old][keep], yy) for k, f in x.items()}
                order = rng.permutation(keep.sum())
                fits["placebo"] = tuned(x["text"][old][keep][order], yy)
                same = topic[old][keep] == topic[t]
                own = yy[same].mean(axis=0) if same.sum() >= 5 else yy.mean(axis=0)
                cache[key] = (
                    b,
                    yy.mean(axis=0),
                    own,
                    fits,
                    past if scope == "seen" else z[keep].T @ z[keep],
                )
            b, mean, own, fits, co = cache[key]
            guess = {"global": mean, "topic": own}
            guess |= {k: f(x["text" if k == "placebo" else k][t][None])[0] for k, f in fits.items()}
            scores = {k: b @ m.reshape(RANK, RANK) @ b.T for k, m in guess.items()}
            scores["one axis"] = np.outer(b[:, 0], b[:, 0])
            scores["past"] = co
            # Ceiling: the votes of a random half of the actors place the item for the others.
            here = centred(v[None])[0]
            half = rng.random(len(v)) < 0.5
            fit = np.linalg.lstsq(
                b[half].T @ b[half] + 1e-3 * np.eye(RANK), b[half].T @ here[half], rcond=None
            )[0]
            row = {"item": items.index[t], "year": year, "issue": topic[t], "scope": scope}
            row |= {"near": near[np.searchsorted(new, t)], "actors": int((v != 0).sum())}
            row |= {k: pair_auc(v, s) for k, s in scores.items()}
            rest = np.where(half, 0, v)
            if min((rest > 0).sum(), (rest < 0).sum()) >= 3:
                row["ceiling"] = pair_auc(rest, np.outer(b @ fit, b @ fit))
                row["text_rest"] = pair_auc(rest, scores["text"])
                row["global_rest"] = pair_auc(rest, scores["global"])
            # How far the item follows the main axis, observed and expected.
            row["aligned"] = (here @ b[:, 0]) ** 2
            row |= {f"aligned_{k}": m.reshape(RANK, RANK)[0, 0] for k, m in guess.items()}
            rows.append(row)
    return rows


# ---------------------------------------------------------------- report


MODELS = ["one axis", "past", "global", "topic", "words", "text", "placebo"]


def summary(name, d, reps=2000):
    from scipy.stats import spearmanr

    rng = np.random.default_rng(0)
    rows = []
    for scope in ("seen", "unseen"):
        for part in ("all", "novel"):
            g = d[(d.scope == scope) & ((part == "all") | (d.near < NEAR))]
            if len(g) < 20:
                continue
            block = pd.factorize(g.year.astype(str) + g.issue.astype(str))[0]
            w = rng.multinomial(
                block.max() + 1, np.full(block.max() + 1, 1 / (block.max() + 1)), reps
            )
            w = w[:, block]
            for m in MODELS:
                gain = (g[m] - g["global"]).to_numpy()
                draws = (w * gain).sum(axis=1) / w.sum(axis=1)
                low, high = np.quantile(draws, [0.025, 0.975])
                row = {"dataset": name, "scope": scope, "part": part, "model": m, "items": len(g)}
                row |= {"auc": g[m].mean(), "gain": gain.mean(), "low": low, "high": high}
                if f"aligned_{m}" in g and m != "global":
                    row["rho_aligned"] = spearmanr(g.aligned, g[f"aligned_{m}"])[0]
                rows.append(row)
            rows.append(
                {"dataset": name, "scope": scope, "part": part, "model": "ceiling (half)"}
                | {"items": int(g.ceiling.notna().sum()), "auc": g.ceiling.mean()}
                | {"gain": (g.ceiling - g.global_rest).mean()}
            )
    return pd.DataFrame(rows)


def run():
    for name, (years, _) in SETUP.items():
        began = time.time()
        with ProcessPoolExecutor(5) as pool:
            parts = pool.map(year_scores, [(name, y, 0) for y in years])
            d = pd.DataFrame([r for p in parts for r in p])
        d.to_parquet(folder() / f"{name}-scores.parquet")
        table = summary(name, d)
        table.to_csv(folder() / f"{name}-summary.csv", index=False, float_format="%.4f")
        print(f"\n{name}: {d.item.nunique()} items, {time.time() - began:.0f} s")
        print(table.round(3).to_string(index=False), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        for n in SETUP:
            print(n, *(len(p) for p in prepare(n)))
    else:
        {"embed": embed, "run": run}[sys.argv[1]]()
