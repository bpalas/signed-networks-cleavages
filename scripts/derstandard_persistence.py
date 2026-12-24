"""Frozen 2019 partitions evaluated in later quarters. Protocol in
docs/research/derstandard-persistence.md. Only aggregates go to stdout."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.sparse import csr_array
from signed_roles.paths import ROOT

from scripts.derstandard_transfer import (
    MIN_VOTES,
    PAIRS,
    TOPICS,
    bootstrap,
    by_comment,
    comment_table,
    evaluable,
    month,
    null_paths,
    partition,
    rate_sides,
)
from scripts.un_transfer import holm, permute

ORIGIN = "2019q1"
LATER = ["2019q2", "2019q3", "2019q4", "2020q1", "2021q1", "2022q1"]
# Added after the first six were evaluated. Later quarters of 2022 stay reserved.
EXTRA = ["2020q2", "2020q3", "2020q4", "2021q2", "2021q3", "2021q4"]
# Confirmation, opened under docs/research/derstandard-2022.md.
RESERVED = ["2022q2", "2022q3", "2022q4"]
OUT = ROOT / "results" / "derstandard-persistence"


def prepare(quarter):
    path = OUT / f"{quarter}.parquet"
    if path.exists():
        return
    OUT.mkdir(parents=True, exist_ok=True)
    year, last = quarter[2:4], 3 * int(quarter[-1])
    votes = pd.concat(month(f"{m:02d}_{year}") for m in range(last - 2, last + 1))
    count = votes.groupby(["voter", "topic"]).size().unstack(fill_value=0)
    count = count.reindex(columns=TOPICS, fill_value=0)
    votes = votes[votes.voter.isin(count.index[count.min(axis=1) >= MIN_VOTES])]
    votes.reset_index(drop=True).to_parquet(path)


def load(quarter):
    return pd.read_parquet(OUT / f"{quarter}.parquet")


def camps(votes):
    """Camp of each voter, labelled by voter identifier."""
    code, names = pd.factorize(votes.voter, sort=True)
    return pd.Series(partition(votes.assign(voter=code), len(names)), index=names)


def halves(votes, seed):
    articles = np.sort(votes.article.unique())
    first = np.random.default_rng(seed).permutation(articles)[: len(articles) // 2]
    mask = votes.article.isin(first)
    return [camps(votes[mask]), camps(votes[~mask])]


def overlap(a, b, voters):
    """Share of voters in the same camp, up to swapping the two labels."""
    a, b = a.reindex(voters, fill_value=0), b.reindex(voters, fill_value=0)
    known = (a != 0) & (b != 0)
    same = (a == b)[known].mean()
    return max(same, 1 - same)


def shared(votes, n):
    """Voter pairs with at least one commonly voted comment."""
    comment = pd.factorize(votes.comment)[0]
    x = csr_array((np.ones(len(votes), "f4"), (votes.voter, comment)), shape=(n, comment.max() + 1))
    return (x @ x.T).toarray() > 0


def pair_counts(votes, n):
    """Commonly voted comments with equal and with opposite votes, for every voter pair."""
    comment = pd.factorize(votes.comment)[0]
    shape = (n, comment.max() + 1)
    up = (votes.sign > 0).to_numpy()
    y, m = (
        csr_array((np.ones(k.sum()), (votes.voter[k], comment[k])), shape=shape) for k in (up, ~up)
    )
    cross = (y @ m.T).toarray()
    return (y @ y.T + m @ m.T).toarray(), cross + cross.T


def pooled(sides, agree, differ):
    """Balanced accuracy over pair-comment observations. One value per partition."""
    sides = np.atleast_2d(sides).astype(float)

    def product(a):
        return np.einsum("ij,ij->i", sides @ a, sides) / a.sum()

    return 0.5 + 0.25 * (product(agree) - product(differ))


def strata(rate, count):
    fifths = pd.qcut(pd.Series(rate).rank(method="first"), 5, labels=False)
    quarters = pd.qcut(pd.Series(count).rank(method="first"), 4, labels=False)
    return (fifths * 4 + quarters).to_numpy()


def new_pairs(test, side, rate, count, old, rng):
    n = len(side)
    agree, differ = pair_counts(test, n)
    keep = ~old
    np.fill_diagonal(keep, False)
    agree, differ = agree * keep, differ * keep
    draws = pooled(permute(rng, side, strata(rate, count)), agree, differ)
    value = pooled(side, agree, differ)[0]
    return {
        "new_pairs": int(np.triu(agree + differ > 0).sum()),
        "new_observations": int((agree + differ).sum() / 2),
        "new_score": value,
        "new_null": draws.mean(),
        "new_rate_score": pooled(rate_sides(rate, side, rng), agree, differ).mean(),
        "new_p": (1 + (draws >= value - 1e-12).sum()) / (1 + len(draws)),
    }


def origin(pair):
    votes = load(ORIGIN)
    train = votes[~votes.topic.isin(pair)]
    negative = (train.sign < 0).groupby(train.voter).agg(["sum", "size"])
    base = negative["sum"].sum() / negative["size"].sum()
    return {
        "side": camps(train),
        "halves": halves(train, 41),
        "rate": (negative["sum"] + base) / (negative["size"] + 1),
        "count": negative["size"],
    }


def evaluate(args):
    quarter, start, stayers = args
    first, votes = load(ORIGIN), load(quarter)
    voters = np.intersect1d(first.voter.unique(), votes.voter.unique())
    n, lag = len(voters), (LATER + EXTRA + RESERVED).index(quarter)

    def recode(x):
        x = x[x.voter.isin(voters)]
        return x.assign(voter=np.searchsorted(voters, x.voter.to_numpy()))

    old = shared(recode(first), n)
    del first
    rows, jobs = [], []
    for p, (pair, past) in enumerate(zip(PAIRS, start, strict=True)):
        train = votes[~votes.topic.isin(pair)]
        now, parts = camps(train), halves(train, 42 + lag)
        side, current = (x.reindex(voters).to_numpy() for x in (past["side"], now))
        rate, count = (past[k].reindex(voters).to_numpy() for k in ("rate", "count"))
        within = [overlap(*past["halves"], voters), overlap(*parts, voters)]
        across = [overlap(a, b, voters) for a in past["halves"] for b in parts]
        for k, topic in enumerate(pair):
            rng = np.random.default_rng([43, lag, p, k])
            held = recode(votes[votes.topic == topic])
            test = evaluable(held, side * current)
            info, weights = comment_table(test, set())
            w = weights.thread.to_numpy()
            frozen, updated = by_comment(test, np.vstack([side, current]))
            low, high = bootstrap(updated - frozen, w, info.article, rng)
            fixed = np.where(np.isin(voters, stayers), side * current, 0)
            same = evaluable(held, fixed)
            v = comment_table(same, set())[1].thread.to_numpy()
            stay = by_comment(same, np.vstack([side, current])) @ v
            rows.append(
                {
                    "quarter": quarter,
                    "pair": "+".join(pair),
                    "topic": topic,
                    "voters": n,
                    "smaller": min((side > 0).sum(), (side < 0).sum()),
                    "comments": len(info),
                    "articles": info.article.nunique(),
                    "votes": len(test),
                    "score": frozen @ w,
                    "current_score": updated @ w,
                    "update_gain": (updated - frozen) @ w,
                    "update_low": low,
                    "update_high": high,
                    "rate_score": (by_comment(test, rate_sides(rate, side, rng)) @ w).mean(),
                    "camp_overlap": overlap(past["side"], now, voters),
                    "halves_within": np.mean(within),
                    "halves_across": np.mean(across),
                    "stayer_comments": len(v),
                    "stayer_score": stay[0],
                    "stayer_current": stay[1],
                    **new_pairs(held, side, rate, count, old.copy(), rng),
                }
            )
            folder = OUT / f"{quarter}-{topic}"
            jobs.append((folder, test, side, weights[["thread"]], 44000 + 10 * lag + 2 * p + k))
    for row, (draws, scores) in zip(rows, null_paths(jobs), strict=True):
        value = draws.w1[draws.observed].item()
        np.testing.assert_allclose(value, row["score"], atol=1e-10)
        distance = abs(np.arange(len(draws)) - draws.observed.to_numpy().argmax())
        row["null"] = draws.w1[~draws.observed].mean()
        row["excess"] = value - row["null"]
        row["far_null"] = draws.w1[distance > 200].mean()
        row["p"] = (draws.w1 >= value - 1e-12).mean()
    return pd.DataFrame(rows)


def decide(frame):
    keys = ["quarter", "pair"]
    joint = frame.groupby(keys, sort=False).agg(p=("p", "max"), excess=("excess", "min"))
    beats = (frame.score > frame.rate_score).groupby([frame.quarter, frame.pair]).all()
    joint["holm"] = holm(joint.p.to_numpy())
    joint["passes"] = (joint.holm <= 0.05) & (joint.excess >= 0.02) & beats.reindex(joint.index)
    frame = frame.merge(joint[["holm", "passes"]].reset_index(), on=keys)
    return frame.assign(new_holm=holm(frame.new_p.to_numpy()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra", action="store_true", help="evaluate the added quarters")
    parser.add_argument("--reserved", action="store_true", help="confirmation in late 2022")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    quarters = RESERVED if args.reserved else EXTRA if args.extra else LATER
    known = [ORIGIN, *LATER, *(EXTRA if args.extra or args.reserved else [])]
    known += RESERVED if args.reserved else []
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(prepare, known))
    stayers = set.intersection(*(set(load(q).voter.unique()) for q in known))
    print(len(stayers), "voters in every quarter")
    with ProcessPoolExecutor(args.workers) as pool:
        start = list(pool.map(origin, PAIRS))
        tasks = [(q, start, sorted(stayers)) for q in quarters]
        frame = pd.concat(pool.map(evaluate, tasks), ignore_index=True)
    if args.reserved:
        # Three confirmatory contrasts. The other pair of topics is descriptive.
        main = frame.topic.isin(PAIRS[0])
        frame = pd.concat([decide(frame[main].reset_index(drop=True)), frame[~main]])
    else:
        frame = decide(frame)
    name = "derstandard-persistence"
    name += "-reserved" if args.reserved else "-extra" if args.extra else ""
    path = ROOT / "docs" / "research" / f"{name}.csv"
    frame.to_csv(path, index=False, float_format="%.6f")
    print(frame.to_string())
