"""Temporal calibration on new dyads. See docs/research/experiments/01-precision.md."""

import argparse
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from scripts.birdwatch_transfer import read, table
from scripts.c2_pairs import evaluation_groups, panels, public
from scripts.un_transfer import REPS, adjacency, axis, side


@dataclass
class Sample:
    total: int
    i: np.ndarray
    j: np.ndarray
    y: np.ndarray
    original: np.ndarray
    score: np.ndarray

    controls: dict = field(default_factory=dict)

    def predict(self, threshold, control=None):
        if control is not None:
            return np.where(self.controls[control] >= threshold, 1, -1)
        if threshold is None:
            return self.original
        return np.where(self.score == threshold, self.original, np.sign(self.score - threshold))


def sample(panel, train, test, rates=None):
    i, j = (panel.index.get_indexer(test[k]) for k in ("i", "j"))
    eligible = (i >= 0) & (j >= 0)
    i, j, y = i[eligible], j[eligible], test.sign.to_numpy()[eligible]
    original = panel.z.to_numpy()[i] * panel.z.to_numpy()[j]
    a, b = (panel.index.get_indexer(train[k]) for k in ("i", "j"))
    ok = (a >= 0) & (b >= 0)
    graph = csr_matrix(
        (train.sign.to_numpy(float)[ok], (a[ok], b[ok])), shape=(len(panel), len(panel))
    )
    graph = graph + graph.T
    z = panel.z.to_numpy()
    support = np.maximum(0, z * (graph @ z)) / (graph.getnnz(axis=1) + 5)
    paths = graph[i].multiply(graph[j])
    neighbor = paths.sum(axis=1).A1 / (paths.getnnz(axis=1) + 5)
    score = (original * support[i] * support[j] + neighbor) / 2
    data = Sample(len(test), i, j, y, original, score)
    if rates is not None:
        r = rates.reindex(panel.index).to_numpy()
        data.controls = {"rates": r[i] * r[j], "neighbors": neighbor}
    return data


def chile(path):
    raw, votes = public(path)
    for start, panel in panels(votes):
        train = votes[(votes.year == start) & (votes.layer == "train")]
        for end, topic, test, groups in evaluation_groups(raw, votes, start):
            if end == start + 4:
                yield topic, end, sample(panel, train, test[groups == "new"])


def birdwatch_votes():
    # Deduplicate within blocks so late revisions cannot remove earlier observations.
    data = read(
        "ratings", ["participantId", "noteId", "createdAtMillis", "version", "agree", "disagree"]
    )
    dates = pd.to_datetime(data.createdAtMillis, unit="ms", utc=True)
    keep = dates.between("2021-01-01", "2021-07-01", inclusive="left")
    data = data[keep & data.version.eq(1) & data.agree.ne(data.disagree)].copy()
    data["period"] = (dates.loc[data.index].dt.month - 1) // 2
    data["vote"] = data.agree - data.disagree
    data = data.sort_values("createdAtMillis").drop_duplicates(
        ["period", "participantId", "noteId"], keep="last"
    )
    return data.merge(read("notes", ["noteId", "tweetId"]), on="noteId", validate="m:1")


def covotes(data):
    """One row per co-rating dyad, retaining ties for history."""
    ids, actors = pd.factorize(data.participantId, sort=True)
    notes, _ = pd.factorize(data.noteId)
    if not len(ids):
        return pd.DataFrame(columns=["i", "j", "sign"])
    x = csr_matrix((data.vote.to_numpy(float), (ids, notes)))
    seen = abs(x)
    i, j = (seen @ seen.T).nonzero()
    i, j = i[i < j], j[i < j]
    signs = np.sign((x @ x.T)[i, j].A1) if len(i) else np.array([])
    return pd.DataFrame({"i": actors[i], "j": actors[j], "sign": signs})


def new_covotes(data, end):
    history = data[data.period < end]
    fresh = data[(data.period == end) & ~data.tweetId.isin(history.tweetId)]
    test = covotes(fresh)
    # Include even a prior note rated in different blocks by the two actors.
    old = covotes(history.drop_duplicates(["participantId", "noteId"], keep="last"))
    seen = pd.MultiIndex.from_frame(test[["i", "j"]]).isin(
        pd.MultiIndex.from_frame(old[["i", "j"]])
    )
    return test[~seen & test.sign.ne(0)]


def birdwatch():
    data = birdwatch_votes()
    for end in (1, 2):
        past = data[data.period == end - 1]
        count = past.participantId.value_counts()
        actors = count[count >= 5].index.sort_values()
        z = side(axis(adjacency(table(past, actors))))
        panel = pd.DataFrame({"z": z}, index=actors)
        train = covotes(past)
        rates = past.groupby("participantId").vote.sum() / (count + 5)
        yield (
            "birdwatch",
            end,
            sample(panel[panel.z != 0], train[train.sign != 0], new_covotes(data, end), rates),
        )


def metrics(y, pred):
    result = {}
    for name, sign in (("agree", 1), ("conflict", -1)):
        actual, selected = y == sign, pred == sign
        correct = int((actual & selected).sum())
        result.update(
            {
                f"{name}_actual": int(actual.sum()),
                f"{name}_predicted": int(selected.sum()),
                f"{name}_correct": correct,
                f"{name}_precision": correct / selected.sum() if selected.any() else np.nan,
                f"{name}_recall": correct / actual.sum() if actual.any() else np.nan,
            }
        )
    precision = np.array([result["agree_precision"], result["conflict_precision"]])
    return dict(
        result,
        minimum=precision.min(),
        maximum=precision.max(),
        balanced=(result["agree_recall"] + result["conflict_recall"]) / 2,
    )


def admissible(row, ref):
    return (
        row["agree_recall"] >= 0.40
        and row["conflict_recall"] >= 0.40
        and (
            ref is None
            or (
                row["balanced"] >= ref["balanced"] - 0.02
                and row["maximum"] >= ref["maximum"] - 0.02
            )
        )
    )


def select(validation, control=None):
    ref = metrics(validation.y, validation.original) if control is None else None
    choices = []
    grid = list(np.arange(-100, 101) / 100)
    if control is None:
        grid.insert(0, None)
    for threshold in grid:
        row = metrics(validation.y, validation.predict(threshold, control))
        if admissible(row, ref):
            key = row["minimum"], row["balanced"], -abs(threshold or 0)
            choices.append((key, threshold))
    if not choices:
        return None if control is None else 0
    return max(choices, key=lambda x: x[0])[1]


def intervals(data, forecasts, rng):
    actors, ids = np.unique(np.r_[data.i, data.j], return_inverse=True)
    i, j = np.split(ids, 2)
    samples = []
    for start in range(0, REPS, 32):
        w = rng.exponential(size=(min(32, REPS - start), len(actors)))
        weights = w[:, i] * w[:, j]
        with np.errstate(invalid="ignore"):
            samples.append(
                np.array(
                    [
                        [
                            (weights @ ((pred == s) & (data.y == s))) / (weights @ (pred == s))
                            for s in (1, -1)
                        ]
                        for pred in forecasts
                    ]
                )
            )
    draws = np.concatenate(samples, axis=2)
    for rates in draws:
        out = {}
        delta = rates.min(axis=0) - draws[0].min(axis=0)
        for name, values in zip(("agree", "conflict", "gain"), (*rates, delta), strict=True):
            out[name + "_low"], out[name + "_high"] = np.quantile(values, [0.025, 0.975])
        yield out


def report(blocks):
    decisions = {}
    rng = np.random.default_rng(435)
    for topic, end, data in blocks:
        validation = topic not in decisions
        if validation:
            decisions[topic] = {
                "axis": (None, None),
                "zero": (0, None),
                "selected": (select(data), None),
            }
            for control in data.controls:
                decisions[topic][control + "_zero"] = (0, control)
                decisions[topic][control + "_selected"] = (select(data, control), control)
        rules = decisions[topic]
        predictions = [data.predict(*rule) for rule in rules.values()]
        ref = metrics(data.y, data.original)
        for (name, (threshold, _)), pred, ci in zip(
            rules.items(), predictions, intervals(data, predictions, rng), strict=True
        ):
            row = metrics(data.y, pred)
            gain = row["minimum"] - ref["minimum"]
            yield dict(
                topic=topic,
                end=end,
                split="validation" if validation else "test",
                model=name,
                threshold=threshold,
                total=data.total,
                pairs=len(data.y),
                coverage=len(data.y) / data.total if data.total else np.nan,
                **row,
                gain=gain,
                **ci,
                passes=admissible(row, ref) and gain >= 0.03,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--path", default="../signed-cleavage-chile/data/mart/signed_network.parquet"
    )
    args = parser.parse_args()
    results = pd.DataFrame([*report(chile(args.path)), *report(birdwatch())])
    print(results.to_csv(index=False, float_format="%.6f"), end="")
