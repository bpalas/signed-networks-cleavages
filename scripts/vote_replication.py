"""Cross-topic alignment and changes in effective dimension from recorded votes."""

import argparse
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control
from signed_roles.sources import fetch

from scripts.topic_power import dimensions

ROOT = "https://raw.githubusercontent.com"
UN = f"{ROOT}/rfordatascience/tidytuesday/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23"
SCDB = f"{ROOT}/mjbommar/scotus-predict-v2/e34e372efb6e20a3d35799ac4013540ee00d5380/data/input"
AREAS = {
    1: "criminal",
    2: "civil_rights",
    3: "first_amendment",
    4: "due_process",
    5: "privacy",
    6: "attorneys",
    7: "unions",
    8: "economic",
    9: "judicial",
    10: "federalism",
    11: "interstate",
    12: "tax",
    13: "miscellaneous",
    14: "private",
}


def united_nations(start=2000, end=2019, *, whole=False):
    def read(name):
        path = fetch(
            f"{UN}/{name}.csv", "vote_layers", f"{name}.csv", "UN Votes, Voeten via TidyTuesday"
        )
        return pd.read_csv(path)

    calls = read("roll_calls")
    issues = read("issues")
    single = issues[~issues.rcid.duplicated(keep=False)]
    if whole:
        calls = calls[
            calls.unres.notna()
            & ~calls.unres.duplicated(keep=False)
            & calls.amend.ne(1)
            & calls.para.ne(1)
        ]
    events = calls.merge(single, on="rcid", validate="1:1")
    events = events[events.date.between(f"{start}-01-01", f"{end}-12-31")].copy()
    events["year"] = events.date.str[:4].astype(int)
    events["period"] = (events.date >= "2010-01-01").astype(int)
    votes = read("unvotes").merge(events, on="rcid", validate="m:1")
    votes["choice"] = votes.vote.map({"yes": 1, "no": -1})
    return votes.rename(columns={"country": "actor", "rcid": "event", "short_name": "topic"})


def supreme_court(start=1995, end=2004, split=2000):
    name = "SCDB_2015_03_justiceCentered_Docket.csv.gz"
    path = fetch(f"{SCDB}/{name}", "vote_layers", name, "SCDB 2015 release")
    data = pd.read_csv(path, encoding="latin1", low_memory=False)
    data = data[data.term.between(start, end)].copy()
    # A consolidated decision can have multiple docket numbers.
    data = data[data.docketId == data.groupby("caseId").docketId.transform("min")].copy()
    data["year"] = data.term
    data["period"] = (data.term >= split).astype(int)
    data["choice"] = data.majority.map({1: -1, 2: 1})
    data["topic"] = data.issueArea.map(AREAS)
    return data.rename(columns={"justice": "actor", "caseId": "event"})


def panels(data):
    votes = data[["actor", "event", "topic", "period", "choice"]].dropna()
    votes = votes[votes.groupby("event").choice.transform("nunique") == 2]
    if votes.duplicated(["actor", "event"]).any():
        raise ValueError("Duplicate vote")
    if votes.groupby("event").topic.nunique().max() != 1:
        raise ValueError("Overlapping topics")
    counts = votes.groupby(["topic", "period"]).event.nunique().unstack(fill_value=0)
    topics = counts.index[counts.min(axis=1) >= 15]
    votes = votes[votes.topic.isin(topics)]
    participation = votes.groupby(["topic", "period", "actor"]).size().unstack(fill_value=0)
    keep = participation.div(votes.groupby(["topic", "period"]).event.nunique(), axis=0).min()
    actors = keep.index[keep >= 0.5]
    if len(actors) < 3 or len(topics) < 3:
        raise ValueError("Insufficient common coverage")
    years = data.drop_duplicates("event").set_index("event").year
    blocks = []
    layers = []
    for topic in topics:
        pair = []
        dates = []
        for t in [0, 1]:
            group = votes[(votes.topic == topic) & (votes.period == t)]
            matrix = group.pivot(index="actor", columns="event", values="choice").reindex(actors)
            matrix = matrix.loc[:, matrix.nunique() == 2]
            if matrix.shape[1] < 2:
                raise ValueError(f"No contested votes for {topic} in period {t}")
            dates.extend(years.loc[matrix.columns])
            pair.append(matrix.to_numpy(dtype=float))
        layers.append(pair)
        blocks.append(np.array(dates))
    return list(topics), layers, blocks


def project(votes):
    # One outer product per decision. Missing votes contribute zero residual.
    centered = np.nan_to_num(votes - np.nanmean(votes, axis=0))
    return centered.T


def axes(matrix, *, regularized_only=False):
    graph = matrix.copy()
    np.fill_diagonal(graph, 0)
    degree = np.abs(graph).sum(axis=1)
    if np.any(degree == 0):
        raise ValueError("Isolated actor")
    scores = []
    for offset in ((degree.mean(),) if regularized_only else (0, degree.mean())):
        scale = 1 / np.sqrt(degree + offset)
        values, vectors = np.linalg.eigh(graph * np.outer(scale, scale))
        if values[-1] - values[-2] < 1e-8:
            raise ValueError("Unidentified axis")
        scores.append(vectors[:, -1] * scale)
    return np.stack(scores)


def experiment(dataset, topics, layers, reps, seed):
    rng = np.random.default_rng(seed)
    n = layers[0][0].shape[0]
    blocks = [(project(np.hstack(pair)), pair[0].shape[1]) for pair in layers]

    def estimate(shuffle):
        result = []
        for block, cut in blocks:
            idx = rng.permutation(len(block)) if shuffle else np.arange(len(block))
            result.append([axes(block[part].T @ block[part]) for part in (idx[:cut], idx[cut:])])
        return np.array(result).transpose(1, 0, 2, 3)

    observed = estimate(False)
    subsets = [tuple(range(len(topics)))]
    if len(topics) > 3:
        subsets.extend(combinations(range(len(topics)), 3))

    def measure(scores):
        return np.array(
            [[dimensions(period[list(indices)]) for indices in subsets] for period in scores]
        )

    actual = measure(observed)
    delta = actual[1] - actual[0]
    null = []
    independent = []
    for _ in range(reps):
        simulated = measure(estimate(True))
        null.append(simulated[1] - simulated[0])
        shuffled = observed.copy()
        for j in range(len(topics)):
            shuffled[:, j] = np.take(observed[:, j], rng.permutation(n), axis=-1)
        independent.append(measure(shuffled))
    null = np.array(null)
    independent = np.array(independent)
    p_drop = (1 + (null <= delta).sum(axis=0)) / (reps + 1)
    p_rise = (1 + (null >= delta).sum(axis=0)) / (reps + 1)
    p_change = np.minimum(1, 2 * np.minimum(p_drop, p_rise))
    p_align = (1 + (independent <= actual).sum(axis=0)) / (reps + 1)
    for j, indices in enumerate(subsets):
        for k, method in enumerate(["standard", "regularized"]):
            yield {
                "dataset": dataset,
                "method": method,
                "scope": "all" if j == 0 else "triple",
                "topics": "+".join(topics[i] for i in indices),
                "actors": n,
                "votes_before": sum(layers[i][0].shape[1] for i in indices),
                "votes_after": sum(layers[i][1].shape[1] for i in indices),
                "before": actual[0, j, k],
                "after": actual[1, j, k],
                "delta": delta[j, k],
                "null_mean": null[:, j, k].mean(),
                "p_drop": p_drop[j, k],
                "p_change": p_change[j, k],
                "p_align_before": p_align[0, j, k],
                "p_align_after": p_align[1, j, k],
            }


def block_test(layers, years, reps, seed):
    # A single split for every topic preserves dependence within each year.
    unique = np.unique(np.concatenate(years))
    half = len(unique) // 2
    matrices = [project(np.hstack(pair)) for pair in layers]

    def contrast(first):
        pairs = []
        for matrix, dates in zip(matrices, years, strict=True):
            mask = np.isin(dates, first)
            pairs.append([axes(x.T @ x) for x in (matrix[mask], matrix[~mask])])
        before, after = np.array(pairs).transpose(1, 0, 2, 3)
        return np.abs(dimensions(after) - dimensions(before))

    observed = contrast(unique[:half])
    if len(unique) == 10:
        # Complementary assignments give identical absolute changes.
        splits = ((unique[0], *rest) for rest in combinations(unique[1:], half - 1))
        null = np.array([contrast(split) for split in splits])
    else:
        rng = np.random.default_rng(seed + 100)
        null = np.array(
            [observed] + [contrast(rng.permutation(unique)[:half]) for _ in range(reps)]
        )
    return (null >= observed - 1e-12).mean(axis=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reps", type=int, default=999)
    args = parser.parse_args()
    if args.reps < 1:
        parser.error("reps must be positive")
    rows = []
    for seed, (dataset, source) in enumerate(
        [("UN", united_nations), ("SCOTUS", supreme_court)], 42
    ):
        topics, layers, years = panels(source())
        results = list(experiment(dataset, topics, layers, args.reps, seed))
        probabilities = block_test(layers, years, args.reps, seed)
        for row, probability in zip(results[:2], probabilities, strict=True):
            row["p_year"] = probability
        rows.extend(results)
    frame = pd.DataFrame(rows)
    for _, part in frame.groupby("scope"):
        frame.loc[part.index, "q_change"] = false_discovery_control(part.p_change)
    full = frame.scope == "all"
    frame.loc[full, "q_year"] = false_discovery_control(frame.loc[full, "p_year"])
    print(frame.to_csv(index=False, float_format="%.6f"), end="")


if __name__ == "__main__":
    main()
