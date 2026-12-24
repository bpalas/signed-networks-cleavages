"""Do the 2021 pandemic camps anticipate the 2022 war camps? Protocol in
docs/research/derstandard-2022.md, part 3. Only aggregates are written to docs/."""

import argparse

import numpy as np
import pandas as pd
from scipy.sparse import csr_array
from scipy.sparse.linalg import LinearOperator, eigsh
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import strata
from scripts.derstandard_transfer import by_comment, evaluable, month, rate_sides
from scripts.fetch_derstandard import table
from scripts.un_transfer import permute, side

OUT = ROOT / "results" / "derstandard-war"
TRAIN = [f"{m:02d}_21" for m in range(7, 13)]
EARLY = ["01_22", "02_22", "03_22"]
TEST = [f"{m:02d}_22" for m in range(4, 13)]
MIN_VOTES, DRAWS, REPS, PERMUTATIONS = 50, 20, 1000, 200
SETS = ["war", "other_international", "inland"]


def tags():
    """Pandemic and war flags per article, from every tag level."""
    data = pd.concat(
        table(
            f"articles_files/articles_file_{y}.tsv",
            usecols=["Article_Id", "Topic_Labels"],
            dtype=str,
        )
        for y in range(13, 23)
    ).drop_duplicates("Article_Id")
    text = data.Topic_Labels.fillna("").str.lower()
    flags = {
        "covid": text.str.contains("corona|covid"),
        "war": text.str.contains("ukraine|russland"),
    }
    return pd.DataFrame(flags).set_axis(data.Article_Id, axis=0)


def group(votes):
    """Training or test set of each vote, empty when it belongs to none."""
    inland, abroad = votes.topic.eq("inland"), votes.topic.eq("international")
    return np.select(
        [abroad & votes.war, abroad, votes.covid, inland],
        ["war", "other_international", "covid", "inland"],
        default="",
    )


def load(name, months):
    path = OUT / f"{name}.parquet"
    if not path.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        flags, parts = tags(), []
        for m in months:
            votes = month(m)
            votes = votes.join(flags, on="article")
            votes["set"] = group(votes)
            parts.append(
                votes.loc[
                    votes.set != "",
                    ["comment", "voter", "author", "sign", "thread", "article", "set"],
                ]
            )
        pd.concat(parts, ignore_index=True).to_parquet(path)
    return pd.read_parquet(path)


def panel(votes, minimum=MIN_VOTES):
    count = votes.groupby(["voter", "set"]).size().unstack(fill_value=0)
    return np.sort(count.index[(count[["covid", "inland"]] >= minimum).all(axis=1)])


def recode(votes, voters):
    votes = votes[votes.voter.isin(voters)]
    return votes.assign(voter=np.searchsorted(voters, votes.voter.to_numpy())).reset_index(
        drop=True
    )


def scores(votes, n):
    """Continuous un_transfer.axis on the comment-centred co-vote matrix, with an iterative solver."""
    comment = pd.factorize(votes.comment)[0]
    sign = votes.sign.to_numpy(float)
    mean = np.bincount(comment, sign) / np.bincount(comment)
    x = csr_array((sign - mean[comment], (votes.voter, comment)), shape=(n, comment.max() + 1))
    a = (x @ x.T).toarray()
    np.fill_diagonal(a, 0)
    degree = abs(a).sum(axis=1)
    active = degree > 1e-10
    scale = np.zeros(n)
    scale[active] = 1 / np.sqrt(degree[active] + degree[active].mean())
    a *= scale[:, None]
    a *= scale
    start = np.random.default_rng(71).standard_normal(n) * active
    vectors = eigsh(LinearOperator((n, n), a.__matmul__, dtype=float), k=1, which="LA", v0=start)[1]
    return vectors[:, 0] * scale


def camps(votes, n):
    return side(scores(votes, n))


def matched(votes, size, rng):
    """Whole articles at random until they hold `size` votes."""
    count = votes.groupby("article").size()
    order = rng.permutation(count.index.to_numpy())
    total = count.loc[order].cumsum().to_numpy()
    if total[-1] < size:
        raise ValueError("Not enough votes to match")
    return votes[votes.article.isin(order[: np.searchsorted(total, size) + 1])]


def weights(info):
    w = 1 / info.groupby("thread").thread.transform("size")
    return (w / w.sum()).to_numpy()


def resample(info, w, columns, rng, reps=REPS):
    """Weighted means of several comment-level columns, resampling whole articles jointly."""
    code = pd.factorize(info.article)[0]
    top = np.stack([np.bincount(code, w * c) for c in columns])
    bottom = np.bincount(code, w)
    draw = rng.integers(len(bottom), size=(reps, len(bottom)))
    return top[:, draw].sum(axis=2) / bottom[draw].sum(axis=1)


def contrast(votes, covid, politics, rate, count, rng, known):
    """Scores of both partitions on the same comments of one test set."""
    usable = np.where((politics != 0).all(axis=0), covid, 0)
    test = evaluable(votes, usable)
    info = test.groupby("comment")[["thread", "article", "author"]].first()
    w = weights(info)
    a = by_comment(test, covid)[0]
    b = by_comment(test, politics).mean(axis=0)
    draws = resample(info, w, [a, b, a - b], rng)
    null = by_comment(test, permute(rng, covid, strata(rate, count))[:PERMUTATIONS]) @ w
    unknown = ~info.author.isin(known).to_numpy() & info.author.notna().to_numpy()
    v = w * unknown
    row = {
        "comments": len(info),
        "articles": info.article.nunique(),
        "votes": len(test),
        "covid": a @ w,
        "politics": b @ w,
        "delta": (a - b) @ w,
        "covid_null": null.mean(),
        "covid_p": (1 + (null >= a @ w).sum()) / (1 + len(null)),
        "rates": (by_comment(test, rate_sides(rate, covid, rng, 20)) @ w).mean(),
        "new_author_comments": int(unknown.sum()),
        "new_author_delta": (a - b) @ v / v.sum() if v.any() else np.nan,
    }
    for k, name in enumerate(("covid", "politics", "delta")):
        row[name + "_low"], row[name + "_high"] = np.percentile(draws[k], [2.5, 97.5])
    return row, draws[2]


def verdict(rows, draws):
    """Reading fixed in the protocol. Test sets hold different articles."""
    war, other = rows["war"], rows["other_international"]
    gap = war["delta"] - other["delta"]
    low, high = np.percentile(draws["war"] - draws["other_international"], [2.5, 97.5])
    better = war["delta"] >= 0.02 and war["delta_low"] > 0 and war["covid_p"] <= 0.05
    if better and gap >= 0.02 and low > 0:
        reading = "reappears"
    elif better:
        reading = "better in general"
    elif war["delta"] <= -0.02 and war["delta_high"] < 0:
        reading = "older politics"
    else:
        reading = "no clear difference"
    return {"gap": gap, "gap_low": low, "gap_high": high, "reading": reading}


def experiment(train, test, early=None):
    if set(train.article) & set(test.article):
        raise ValueError("Article shared between training and test")
    voters = panel(train)
    known = set(train[train.voter.isin(voters)].author.dropna())
    train, test = recode(train, voters), recode(test, voters)
    n = len(voters)
    rng = np.random.default_rng(72)
    pandemic, inland = (train[train.set == k] for k in ("covid", "inland"))
    # Both sources get the same number of votes. The smaller one is used whole.
    size = min(len(pandemic), len(inland))
    if len(pandemic) > size:
        raise ValueError("Pandemic votes exceed the political pool")
    covid = camps(pandemic, n)
    politics = np.stack([camps(matched(inland, size, rng), n) for _ in range(DRAWS)])
    politics *= np.where((politics * politics[0]).sum(axis=1) >= 0, 1, -1)[:, None]
    both = pd.concat([pandemic, inland])
    count = np.bincount(both.voter, minlength=n)
    negative = np.bincount(both.voter, both.sign < 0, n)
    rate = (negative + negative.sum() / count.sum()) / (count + 1)
    rows, draws = {}, {}
    for name in SETS:
        held = test[test.set == name]
        rows[name], draws[name] = contrast(held, covid, politics, rate, count, rng, known)
        print(name, rows[name], flush=True)
    same = np.array([(covid == z)[(covid != 0) & (z != 0)].mean() for z in politics])
    summary = {
        "panel": n,
        "training_votes": size,
        "smaller_covid": min((covid > 0).sum(), (covid < 0).sum()),
        "smaller_politics": min((politics[0] > 0).sum(), (politics[0] < 0).sum()),
        "overlap": np.maximum(same, 1 - same).mean(),
        **verdict(rows, draws),
    }
    if early is not None:
        # Descriptive ceiling: camps learned on the first weeks of war coverage.
        first = recode(early, voters)
        own = camps(first[first.set == "war"], n)
        held = evaluable(test[test.set == "war"], own * covid * (politics != 0).all(axis=0))
        w = weights(held.groupby("comment")[["thread"]].first())
        value = by_comment(held, np.vstack([own, covid, politics])) @ w
        summary.update(early_war=value[0], early_covid=value[1], early_politics=value[2:].mean())
    return pd.DataFrame(rows).T.rename_axis("set").reset_index(), pd.DataFrame([summary])


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    rows, summary = experiment(load("train", TRAIN), load("test", TEST), load("early", EARLY))
    docs = ROOT / "docs" / "research"
    rows.to_csv(docs / "derstandard-war.csv", index=False, float_format="%.6f")
    summary.to_csv(docs / "derstandard-war-summary.csv", index=False, float_format="%.6f")
    print(summary.T.to_string())
