"""Train unsupervised topic models, using annotations only for evaluation."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.panel_sources import SPLITS, dataset

OUT = Path("docs/research/experiments/05")
CACHE = Path("data/interim/benchmark05")
SEEDS = (51, 52, 53)


def pair_metrics(truth, clusters):
    from sklearn.metrics import adjusted_mutual_info_score
    from sklearn.metrics.cluster import contingency_matrix

    counts = contingency_matrix(truth, clusters)

    def pairs(x):
        return (x * (x - 1)).sum() / 2

    tp = pairs(counts)
    predicted = pairs(counts.sum(0))
    positive = pairs(counts.sum(1))
    return {
        "ami": adjusted_mutual_info_score(truth, clusters),
        "precision": tp / predicted if predicted else 0,
        "recall": tp / positive if positive else 0,
        "f1": 2 * tp / (predicted + positive) if predicted + positive else 0,
        "largest": counts.sum(0).max() / counts.sum(),
        "groups": len(np.unique(clusters)),
    }


def assignments(text, train, valid):
    from sklearn.cluster import KMeans
    from sklearn.decomposition import NMF, LatentDirichletAllocation, TruncatedSVD
    from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
    from sklearn.preprocessing import normalize

    vec = CountVectorizer(stop_words="english", min_df=2, ngram_range=(1, 2), max_df=0.95)
    vec.fit(text[train])
    counts = vec.transform(text)
    tfidf = TfidfTransformer(sublinear_tf=True).fit(counts[train]).transform(counts)
    for seed in SEEDS:
        reduced = normalize(TruncatedSVD(32, random_state=seed).fit(tfidf[train]).transform(tfidf))
        for k in (4, 6, 9):
            for method, x in [("kmeans", tfidf), ("lsa", reduced)]:
                model = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(x[train])
                yield method, k, seed, model.predict(x)
            for method, est, x in [
                (
                    "nmf",
                    NMF(
                        n_components=k,
                        init="nndsvdar",
                        solver="mu",
                        tol=1e-3,
                        max_iter=800,
                        random_state=seed,
                    ),
                    tfidf,
                ),
                (
                    "lda",
                    LatentDirichletAllocation(n_components=k, max_iter=15, random_state=seed),
                    counts,
                ),
            ]:
                est.fit(x[train])
                # Keep NMF stopping criteria independent across partitions.
                z = np.zeros(len(text), dtype=int)
                for mask in (train, valid, ~(train | valid)):
                    z[mask] = est.transform(x[mask]).argmax(axis=1)
                yield method, k, seed, z


def run(name, events, ballots):
    train = (events.part == "train").to_numpy()
    valid = (events.part == "validation").to_numpy()
    test = (events.part == "test").to_numpy()
    labels = {}
    rows = []
    for method, k, seed, z in assignments(events.text, train, valid):
        labels[method, k, seed] = z
        rows.append(
            {
                "dataset": name,
                "method": method,
                "k": k,
                "seed": seed,
                **pair_metrics(events.topic.to_numpy()[valid], z[valid]),
            }
        )
    scores = pd.DataFrame(rows)
    ranking = (
        scores.groupby(["method", "k"], as_index=False)
        .ami.mean()
        .sort_values(["ami", "method", "k"], ascending=[False, True, True])
    )
    winners = ranking.drop_duplicates("method")
    final = []
    for r in winners.itertuples():
        events[r.method] = labels[r.method, r.k, SEEDS[0]]
        for seed in SEEDS:
            z = labels[r.method, r.k, seed]
            final.append(
                {
                    "dataset": name,
                    "method": r.method,
                    "k": r.k,
                    "seed": seed,
                    "validation_ami": r.ami,
                    "winner": r.method == winners.iloc[0].method,
                    **pair_metrics(events.topic.to_numpy()[test], z[test]),
                }
            )
    events.to_parquet(CACHE / f"{name}-events.parquet")
    np.save(CACHE / f"{name}-votes.npy", ballots.to_numpy(dtype=float))
    coverage = []
    for part, e in events.groupby("part"):
        x = ballots.loc[e.index].to_numpy(dtype=float)
        coverage.append(
            {
                "dataset": name,
                "part": part,
                "documents": len(e),
                "topics": e.topic.nunique(),
                "actors": np.isfinite(x).any(axis=0).sum(),
                "yes": (x == 1).sum(),
                "no": (x == -1).sum(),
                "abstained": (x == 0).sum(),
            }
        )
    return scores, pd.DataFrame(final), pd.DataFrame(coverage)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    outputs = [run(k, *dataset(k)) for k in SPLITS]
    for i, filename in enumerate(["validation", "test", "coverage"]):
        table = pd.concat([o[i] for o in outputs])
        table.to_csv(OUT / f"topics-{filename}.csv", index=False, float_format="%.8f")
        if i == 1:
            summary = (
                pd.read_csv(OUT / "topics-test.csv")
                .drop(columns="seed")
                .groupby(["dataset", "method", "k"], as_index=False)
                .mean(numeric_only=True)
            )
            summary.to_csv(OUT / "summary.csv", index=False, float_format="%.8f")
            print(summary.round(3))
        if i == 2:
            print(table)
