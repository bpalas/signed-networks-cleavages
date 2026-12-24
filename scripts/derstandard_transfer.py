"""One training partition, two held topics, on DerStandard. Protocol in
docs/research/derstandard-pilot.md. Only aggregates go to stdout."""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_array
from scipy.stats import rankdata
from signed_roles.paths import JULIA_PROJECT, ROOT
from signed_roles.runner import julia_executable

from scripts.fetch_derstandard import table
from scripts.margin_transfer import consensus
from scripts.un_transfer import holm, projector

TOPICS = ["inland", "international", "panorama", "wirtschaft", "sport", "web"]
PAIRS = [("inland", "international"), ("sport", "web")]
MIN_VOTES = 20
POSITIONS, SWEEPS = 1000, 20
WEIGHTS = ["thread", "comment", "new_author"]


def month(name):
    """Votes of one month (MM_YY) with the thread, article and topic of their comment."""
    comments = table(
        f"comments_files/comments_file_{name}.tsv",
        usecols=["Comment_Id", "Origin_Parent_Id", "Article_Id"],
        dtype=str,
    ).drop_duplicates("Comment_Id")
    articles = pd.concat(
        table(f"articles_files/articles_file_{y}.tsv", usecols=["Article_Id", "Topic_1"], dtype=str)
        for y in range(13, int(name[-2:]) + 1)
    ).drop_duplicates()
    comments = comments.merge(articles, on="Article_Id", validate="m:1")
    comments = comments[comments.Topic_1.isin(TOPICS)]
    votes = table(
        f"votes_files/votes_file_{name}.tsv",
        usecols=["Comment_Id", "Voter_Id", "Author_Id", "Pos", "Neg"],
        dtype={"Comment_Id": str, "Voter_Id": str, "Author_Id": str, "Pos": "i1", "Neg": "i1"},
    )
    votes = votes[votes.Voter_Id.notna()].drop_duplicates(["Comment_Id", "Voter_Id"])
    votes["sign"] = votes.pop("Pos") - votes.pop("Neg")
    votes = votes.merge(comments, on="Comment_Id", validate="m:1")
    votes.columns = ["comment", "voter", "author", "sign", "thread", "article", "topic"]
    return votes


def panel(votes):
    count = votes.groupby(["voter", "topic"]).size().unstack(fill_value=0)
    count = count.reindex(columns=TOPICS, fill_value=0)
    votes = votes[votes.voter.isin(count.index[count.min(axis=1) >= MIN_VOTES])].copy()
    votes["voter"] = pd.factorize(votes.voter, sort=True)[0]
    return votes.reset_index(drop=True)


def adjacency(votes, n):
    """Sparse version of un_transfer.adjacency, one outer product per comment."""
    comment, ids = pd.factorize(votes.comment)
    sign = votes.sign.to_numpy(float)
    mean = np.bincount(comment, sign) / np.bincount(comment)
    x = csr_array((sign - mean[comment], (votes.voter, comment)), shape=(n, len(ids)))
    a = (x @ x.T).toarray()
    np.fill_diagonal(a, 0)
    return a


def partition(votes, n):
    return consensus(sum(projector(adjacency(g, n)) for _, g in votes.groupby("topic")))


def evaluable(votes, side):
    votes = votes[side[votes.voter] != 0]
    g = votes.groupby("comment").sign
    n, total = g.transform("size"), g.transform("sum")
    return votes[(n >= 3) & (total.abs() < n)]


def by_comment(votes, sides):
    """Balanced pair accuracy. One row per partition, one column per comment."""
    comment = pd.factorize(votes.comment, sort=True)[0]
    sides = np.atleast_2d(sides)[:, votes.voter]
    up = (votes.sign > 0).to_numpy()
    size = comment.max() + 1
    ny, nn = (np.bincount(comment[k], minlength=size) for k in (up, ~up))
    agree = ny * (ny - 1) + nn * (nn - 1)
    out = []
    for z in sides:
        y, n = (np.bincount(comment[k], z[k], size) for k in (up, ~up))
        out.append(0.5 + 0.25 * ((y**2 + n**2 - ny - nn) / agree - y * n / (ny * nn)))
    return np.array(out)


def comment_table(votes, seen_authors):
    info = votes.groupby("comment")[["thread", "article", "author"]].first()
    per_thread = info.groupby("thread").thread.transform("size")
    w = pd.DataFrame({"thread": 1 / per_thread, "comment": 1.0})
    known = info.author.isin(seen_authors) | info.author.isna()
    w["new_author"] = np.where(known, 0, w.thread)
    return info, w / w.sum()


def rate_sides(rate, side, rng, ties=100):
    """Split by training rate of negative votes, keeping the predicted camp sizes."""
    low = 1 if rate[side > 0].mean() < rate[side < 0].mean() else -1
    order = np.argsort(rate + rng.random((ties, len(rate))) * 1e-10, axis=1)
    out = np.full(order.shape, -low, dtype=float)
    np.put_along_axis(out, order[:, : (side == low).sum()], low, axis=1)
    return out


def features(votes, side, rate):
    """Propensities and the leave-one-out camp term for comments with three or more votes."""
    votes = votes[votes.groupby("comment").sign.transform("size") >= 3]
    comment = pd.factorize(votes.comment)[0]
    neg = (votes.sign < 0).to_numpy(float)
    z, r = side[votes.voter], rate[votes.voter]
    others = np.bincount(comment)[comment] - 1

    def rest(x):
        return np.bincount(comment, x)[comment] - x

    def logit(p):
        return np.log(p / (1 - p))

    base = rate.mean()
    received = (rest(neg) + base) / (others + 1)
    camp = z * rest(z * (neg - r)) / others
    x = np.column_stack([np.ones(len(neg)), logit(r), logit(received), camp])
    return x, neg, votes.article.to_numpy()


def logistic(x, y):
    beta = np.zeros(x.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ beta))
        step = np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x, x.T @ (y - p))
        beta += step
        if abs(step).max() < 1e-8:
            return beta
    raise ValueError("Logistic regression did not converge")


def auc(score, y):
    ranks, positive = rankdata(score), y > 0
    n = positive.sum()
    return (ranks[positive].sum() - n * (n + 1) / 2) / (n * (len(y) - n))


def bootstrap(value, weight, group, rng, reps=1000):
    """Percentile interval of a weighted mean, resampling whole groups."""
    code = pd.factorize(group)[0]
    top, bottom = np.bincount(code, value * weight), np.bincount(code, weight)
    draw = rng.integers(len(top), size=(reps, len(top)))
    return np.percentile(top[draw].sum(axis=1) / bottom[draw].sum(axis=1), [2.5, 97.5])


def individual(fit_on, test_on, side, rate, rng):
    x, y, _ = features(fit_on, side, rate)
    u, v, article = features(test_on, side, rate)
    loss, area, camp = [], [], np.nan
    for columns in (slice(3), slice(4)):
        beta = logistic(x[:, columns], y)
        eta = u[:, columns] @ beta
        loss.append(np.logaddexp(0, eta) - v * eta)
        area.append(auc(eta, v))
        camp = beta[-1]
    gain = loss[0] - loss[1]
    low, high = bootstrap(gain, np.ones(len(gain)), article, rng)
    return {
        "votes": len(v),
        "negative": v.mean(),
        "loss_rates": loss[0].mean(),
        "loss_camps": loss[1].mean(),
        "gain": gain.mean(),
        "gain_low": low,
        "gain_high": high,
        "auc_rates": area[0],
        "auc_camps": area[1],
        "camp_coefficient": camp,
    }


def flip_influence(votes, side, weight):
    """Largest change in the weighted score after moving one person to the other camp."""
    base = by_comment(votes, side)[0]
    comment = pd.factorize(votes.comment, sort=True)[0]
    votes = votes.assign(code=comment)
    order = votes.sort_values("code")
    start = np.searchsorted(order.code, np.arange(len(base) + 1))
    voter, sign = order.voter.to_numpy(), order.sign.to_numpy()
    y, n = (np.bincount(order.code[k], side[voter[k]], len(base)) for k in (sign > 0, sign < 0))
    ny, nn = (np.bincount(order.code[k], minlength=len(base)) for k in (sign > 0, sign < 0))
    agree = ny * (ny - 1) + nn * (nn - 1)
    code = np.repeat(np.arange(len(base)), np.diff(start))
    z, up = side[voter], sign > 0
    a, b = y[code] - 2 * z * up, n[code] - 2 * z * ~up
    new = 0.5 + 0.25 * ((a**2 + b**2 - (ny + nn)[code]) / agree[code] - a * b / (ny * nn)[code])
    return abs(np.bincount(voter, (new - base[code]) * weight[code])).max()


def own_topic(votes, side, rng):
    """Partition learned on half the articles of the held topic, scored on the other half."""
    articles = rng.permutation(votes.article.unique())
    half = votes.article.isin(articles[: len(articles) // 2])
    own = consensus(projector(adjacency(votes[half], len(side))))
    active = np.where(own != 0, side, 0)
    test = evaluable(votes[~half], active)
    weight = comment_table(test, set())[1].thread.to_numpy()
    scores = by_comment(test, np.vstack([own, side])) @ weight
    agree = (own == side)[(own != 0) & (side != 0)].mean()
    return {
        "own_score": scores[0],
        "outside_score": scores[1],
        "camp_overlap": max(agree, 1 - agree),
    }


def null_paths(jobs, positions=POSITIONS, sweeps=SWEEPS):
    for folder, votes, side, weights, seed in jobs:
        folder.mkdir(parents=True, exist_ok=True)
        x = pd.DataFrame(
            {
                "voter": pd.factorize(votes.voter, sort=True)[0] + 1,
                "comment": pd.factorize(votes.comment, sort=True)[0] + 1,
                "sign": votes.sign.to_numpy("i8"),
                "side": side[votes.voter].astype("i8"),
            }
        ).sort_values(["voter", "comment"], ignore_index=True)
        x.to_feather(folder / "votes.arrow", compression="uncompressed")
        weights.reset_index(drop=True).to_feather(
            folder / "weights.arrow", compression="uncompressed"
        )
        (folder / "seed").write_text(str(seed))
    folders = [str(job[0]) for job in jobs]
    subprocess.run(
        [
            julia_executable(),
            f"--project={JULIA_PROJECT}",
            f"--threads={min(4, len(jobs))}",
            str(ROOT / "julia" / "margin_path.jl"),
            str(positions),
            str(sweeps),
            *folders,
        ],
        check=True,
    )
    for folder in folders:
        yield (
            pd.read_feather(Path(folder) / "draws.arrow"),
            pd.read_feather(Path(folder) / "comments.arrow"),
        )


def experiment(votes, out):
    n = votes.voter.max() + 1
    cells, jobs = [], []
    for p, pair in enumerate(PAIRS):
        train = votes[~votes.topic.isin(pair)]
        side = partition(train, n)
        negative = np.bincount(train.voter, train.sign < 0)
        count = np.bincount(train.voter)
        rate = (negative + negative.sum() / count.sum()) / (count + 1)
        for k, topic in enumerate(pair):
            held = votes[votes.topic == topic]
            test = evaluable(held, side)
            info, weights = comment_table(test, set(train.author.dropna()))
            cells.append((pair, topic, side, rate, held, test, info, weights))
            jobs.append((out / f"{p}-{topic}", test, side, weights, 31000 + 10 * p + k))
    rows, extra = [], []
    for i, (cell, (draws, scores)) in enumerate(zip(cells, null_paths(jobs), strict=True)):
        pair, topic, side, rate, held, test, info, weights = cell
        rng = np.random.default_rng(32000 + i)
        observed = by_comment(test, side)[0]
        np.testing.assert_allclose(observed, scores.score, atol=1e-10)
        w = weights.thread.to_numpy()
        row = {
            "pair": "+".join(pair),
            "topic": topic,
            "panel": n,
            "predicted": np.count_nonzero(side),
            "smaller": min((side > 0).sum(), (side < 0).sum()),
            "comments": len(info),
            "threads": info.thread.nunique(),
            "articles": info.article.nunique(),
            "votes": len(test),
            "new_author_comments": (weights.new_author > 0).sum(),
        }
        for j, name in enumerate(WEIGHTS, 1):
            x = draws[f"w{j}"]
            value = x[draws.observed].item()
            row.update(
                {
                    name + "_score": value,
                    name + "_null": x[~draws.observed].mean(),
                    name + "_excess": value - x[~draws.observed].mean(),
                    name + "_null_sd": x[~draws.observed].std(),
                    name + "_p": (x >= value - 1e-12).mean(),
                }
            )
        # Post hoc. The chain leaves the data slowly, so thread_null is conservative.
        distance = abs(np.arange(len(draws)) - draws.observed.to_numpy().argmax())
        row["far_null"] = draws.w1[distance > 200].mean()
        low, high = bootstrap(observed - scores.null.to_numpy(), w, info.article, rng)
        row.update(excess_low=low, excess_high=high)
        row["rate_score"] = (by_comment(test, rate_sides(rate, side, rng)) @ w).mean()
        row["flip"] = flip_influence(test, side, w)
        row.update(own_topic(held, side, rng))
        rows.append(row)
        other = next(c[4] for c in cells if c[0] == pair and c[1] != topic)
        extra.append(
            {"pair": row["pair"], "topic": topic, **individual(other, held, side, rate, rng)}
        )
    frame = pd.DataFrame(rows)
    joint = frame.groupby("pair", sort=False).agg(
        p=("thread_p", "max"), excess=("thread_excess", "min")
    )
    joint["beats_rates"] = (frame.thread_score > frame.rate_score).groupby(frame.pair).all()
    joint["holm"] = holm(joint.p.to_numpy())
    joint["passes"] = (joint.holm <= 0.05) & (joint.excess >= 0.02) & joint.beats_rates
    return frame.merge(joint[["holm", "passes"]], on="pair"), pd.DataFrame(extra)


def without_most_active(votes, share):
    """Post hoc sensitivity. Drop the given share of voters with the most votes."""
    count = votes.voter.value_counts()
    votes = votes[~votes.voter.isin(count.index[: round(share * len(count))])].copy()
    votes["voter"] = pd.factorize(votes.voter, sort=True)[0]
    return votes


def load(quarter, out):
    """Panel votes of the given months, cached in `out` together with the month list."""
    cache, record = out / "votes.parquet", out / "months.json"
    if not cache.exists():
        out.mkdir(parents=True, exist_ok=True)
        data = panel(pd.concat(map(month, quarter), ignore_index=True))
        record.write_text(json.dumps(list(quarter)))
        data.to_parquet(cache)
    elif not record.exists() or json.loads(record.read_text()) != list(quarter):
        stored = record.read_text() if record.exists() else "unrecorded months"
        raise SystemExit(
            f"{cache} holds {stored}, not {list(quarter)}. Use another --name or delete it."
        )
    return pd.read_parquet(cache)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--months", nargs="+", default=["01_19", "02_19", "03_19"])
    parser.add_argument("--name", default="derstandard-pilot")
    parser.add_argument("--prepare", action="store_true", help="only cache the panel votes")
    parser.add_argument("--drop-active", type=float, default=0, help="share of voters to drop")
    args = parser.parse_args()
    out = ROOT / "results" / args.name
    data = load(args.months, out)
    if args.drop_active:
        data = without_most_active(data, args.drop_active)
        args.name += "-less-active"
    print(json.dumps({"voters": int(data.voter.nunique()), "votes": len(data)}))
    if not args.prepare:
        docs = ROOT / "docs" / "research"
        main, votes = experiment(data, ROOT / "results" / args.name)
        main.to_csv(docs / f"{args.name}.csv", index=False, float_format="%.6f")
        votes.to_csv(docs / f"{args.name}-votes.csv", index=False, float_format="%.6f")
        print(main.T.to_string(), votes.T.to_string(), sep="\n\n")
