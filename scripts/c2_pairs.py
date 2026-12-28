"""Temporal transfer. Default public pilot, --v5 for verified private data."""

import argparse

import numpy as np
import pandas as pd

from scripts.chile_v5 import TOPICS, aggregate, fit, load, score
from scripts.un_transfer import REPS, holm, permute


def public(path):
    d = pd.read_parquet(path)
    d["year"] = 2014 + (d.semester.str[:4].astype(int) - 2014) // 4 * 4
    d["layer"] = d.macro_topic.map({"pension_afp": "pensions", "seguridad": "security"}).fillna(
        "train"
    )
    d[["i", "j"]] = np.sort(d[["actor_1", "actor_2"]].to_numpy(), axis=1)
    d["sign"] = d.n_pos.astype(int) - d.n_neg.astype(int)
    d = d[(d.i != d.j) & d.year.between(2014, 2022)]
    votes = d.groupby(["year", "layer", "i", "j"]).sign.sum()
    return d, np.sign(votes[votes != 0]).reset_index()


def classify(test, raw, start, end):
    def seen(frame):
        return pd.MultiIndex.from_frame(test[["i", "j"]]).isin(
            pd.MultiIndex.from_frame(frame[["i", "j"]].drop_duplicates())
        )

    return np.select(
        [seen(raw[(raw.year == start) & (raw.layer == "train")]), seen(raw[raw.year < end])],
        ["train", "other_prior"],
        default="new",
    )


def predictions(panel, test):
    i, j = (panel.index.get_indexer(test[k]) for k in ("i", "j"))
    ok = (i >= 0) & (j >= 0)
    i, j, y = i[ok], j[ok], test.sign.to_numpy()[ok]
    z, rate = panel.z.to_numpy(), panel.centered.to_numpy()
    base = np.where(rate[i] + rate[j] >= 0, 1, -1)
    return i, j, y, z[i] * z[j], base


def evaluate(panel, draws, test, rng):
    i, j, y, pred, base = predictions(panel, test)
    row = {
        "total": len(test),
        "pairs": len(y),
        "positive": sum(y > 0),
        "negative": sum(y < 0),
        "coverage": len(y) / len(test) if len(test) else np.nan,
    }
    if len(np.unique(y)) < 2:
        return row
    values = score(draws, i, j, y)
    gain = (pred == y).astype(float) - (base == y)
    samples = np.zeros(REPS)
    delta = 0
    for s in (-1, 1):
        g = gain[y == s]
        delta += g.mean() / 2
        counts = rng.multinomial(len(g), np.bincount(g.astype(int) + 1, minlength=3) / len(g), REPS)
        samples += (counts[:, 2] - counts[:, 0]) / (2 * len(g))
    low, high = np.quantile(samples, [0.025, 0.975])
    return dict(
        row,
        axis=values[0],
        baseline=values[0] - delta,
        delta=delta,
        low=low,
        high=high,
        p=(values >= values[0]).mean(),
    )


def panels(votes):
    for start in (2014, 2018):
        train = votes[(votes.year == start) & (votes.layer == "train")]
        panel = fit(train)
        ends = pd.concat([train.set_index(k).sign for k in ("i", "j")])
        panel["centered"] = (ends > 0).groupby(level=0).mean() - (ends > 0).mean()
        yield start, panel


def evaluation_groups(raw, votes, start):
    for end in range(start + 4, 2026, 4):
        for topic in TOPICS:
            test = votes[(votes.year == end) & (votes.layer == topic)]
            yield end, topic, test, classify(test, raw, start, end)


def precision_rows(panel, test, rng):
    """Descriptive check added after the original balanced accuracy analysis."""
    i, j, y, axis, baseline = predictions(panel, test)
    # Share each actor weight across all incident pairs and both models.
    ids = np.union1d(i, j)
    weights = rng.exponential(size=(REPS, len(ids)))
    pair_weights = weights[:, np.searchsorted(ids, i)] * weights[:, np.searchsorted(ids, j)]
    for model, pred in (("axis", axis), ("baseline", baseline)):
        for sign in (1, -1):
            mask = pred == sign
            actual = y == sign
            predicted, observed = int(mask.sum()), int(actual.sum())
            correct = int((mask & actual).sum())
            low = high = np.nan
            if predicted:
                w = pair_weights[:, mask]
                rates = (w @ actual[mask]) / w.sum(axis=1)
                low, high = np.quantile(rates, [0.025, 0.975])
            yield {
                "model": model,
                "sign": sign,
                "total": len(test),
                "pairs": len(y),
                "coverage": len(y) / len(test) if len(test) else np.nan,
                "observed": observed,
                "predicted": predicted,
                "correct": correct,
                "prevalence": observed / len(y) if len(y) else np.nan,
                "precision": correct / predicted if predicted else np.nan,
                "low": low,
                "high": high,
                "recall": correct / observed if observed else np.nan,
                "accuracy": (pred == y).mean() if len(y) else np.nan,
            }


def precision_report(raw, votes):
    rng = np.random.default_rng(434)
    rows = []
    for start, panel in panels(votes):
        for end, topic, test, groups in evaluation_groups(raw, votes, start):
            for row in precision_rows(panel, test[groups == "new"], rng):
                rows.append({"start": start, "end": end, "topic": topic, **row})
    return pd.DataFrame(rows)


def run(raw, votes):
    rng = np.random.default_rng(428)
    rows = []
    for start, panel in panels(votes):
        draws = np.vstack([panel.z, permute(rng, panel.z.to_numpy(), panel.strata.to_numpy())])
        for end, topic, test, groups in evaluation_groups(raw, votes, start):
            for group in ("new", "train", "other_prior"):
                result = evaluate(panel, draws, test[groups == group], rng)
                rows.append(dict(start=start, end=end, topic=topic, group=group, **result))
    out = pd.DataFrame(rows)
    main = out.group == "new"
    out["holm"] = np.nan
    if "p" in out:
        out.loc[main, "holm"] = holm(out.loc[main, "p"].fillna(1))
        out.loc[out.p.isna(), "holm"] = np.nan
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v5", action="store_true")
    parser.add_argument(
        "--precision", action="store_true", help="Per-sign precision and recall on new pairs"
    )
    parser.add_argument(
        "--path", default="../signed-cleavage-chile/data/mart/signed_network.parquet"
    )
    args = parser.parse_args()
    if args.v5:
        data = load()
        data = data[data.i != data.j]
        table = aggregate(data)
    else:
        data, table = public(args.path)
    report = precision_report if args.precision else run
    print(report(data, table).to_csv(index=False, float_format="%.6f"), end="")
