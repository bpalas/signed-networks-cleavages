"""Is there a division specific to the war in Ukraine? Plan in docs/research/derstandard-war.md.

Reuses the vote caches of scripts.derstandard_war. Only aggregates are written to docs/.
"""

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import pair_counts, shared
from scripts.derstandard_precision import measures
from scripts.derstandard_transfer import by_comment, evaluable
from scripts.derstandard_war import EARLY, TEST, load, matched, recode, scores, weights
from scripts.fetch_derstandard import table
from scripts.un_transfer import side

CONTROLS = ["usa", "deutschland", "korruptionsvorwuerfe", "bildung"]
SUBJECTS = ["war", *CONTROLS]
VOTES, DRAWS, REPS = 50_000, 20, 1000


def subjects(articles):
    """Subject of each article, empty for the pandemic and for other sections."""
    text = articles.Topic_Labels.fillna("").str.lower()
    war, covid = text.str.contains("ukraine|russland"), text.str.contains("corona|covid")
    abroad, inland = articles.Topic_1.eq("international"), articles.Topic_1.eq("inland")
    pick = [covid & ~(abroad & war), abroad & war, war]
    names = ["", "war", ""]
    for name in CONTROLS:
        section, level = (abroad, "Topic_3") if name in CONTROLS[:2] else (inland, "Topic_2")
        pick.append(section & articles[level].eq(name))
        names.append(name)
    return np.select([*pick, abroad | inland], [*names, "general"], default="")


def read():
    """Votes of 2022 with subject, section and month of the article."""
    articles = table("articles_files/articles_file_22.tsv", dtype=str).drop_duplicates("Article_Id")
    date = pd.to_datetime(articles.Timestamp.astype("int64"), unit="s", utc=True)
    info = pd.DataFrame(
        {
            "subject": subjects(articles),
            "section": articles.Topic_1.to_numpy(),
            "month": date.dt.tz_convert("Europe/Vienna").dt.month.to_numpy(),
        },
        index=articles.Article_Id,
    )
    votes = pd.concat([load("early", EARLY), load("test", TEST)], ignore_index=True)
    return votes.drop(columns="set").join(info, on="article")


def panel(train, minimum=50):
    kind = np.where(train.subject.eq("war"), "war", train.section)
    count = train.groupby(["voter", kind]).size().unstack(fill_value=0)
    return np.sort(count.index[(count[["war", "inland", "international"]] >= minimum).all(axis=1)])


def advantage(train, test, subject, n, rng, known=frozenset(), size=VOTES, draws=DRAWS):
    """Own minus general score on one subject, averaged over matched article draws."""
    own, general = (train[train.subject == k] for k in (subject, "general"))
    held = test[test.subject == subject]
    articles = np.sort(held.article.unique())
    take = rng.integers(len(articles), size=(REPS, len(articles)))
    values, boot, fresh, comments = [], [], [], []
    for _ in range(draws):
        a, b = (side(scores(matched(x, size, rng), n)) for x in (own, general))
        usable = evaluable(held, a * b)
        info = usable.groupby("comment")[["thread", "article", "author"]].first()
        w = weights(info)
        pair = np.stack([by_comment(usable, z)[0] for z in (a, b)])
        code = np.searchsorted(articles, info.article)
        top = np.stack([np.bincount(code, w * x, len(articles)) for x in pair])
        bottom = np.bincount(code, w, len(articles))
        values.append(pair @ w)
        boot.append(top[:, take].sum(axis=2) / bottom[take].sum(axis=1))
        new = w * (info.author.notna() & ~info.author.isin(known)).to_numpy()
        fresh.append((pair[0] - pair[1]) @ new / new.sum() if new.any() else np.nan)
        comments.append(len(info))
    values, boot = np.array(values), np.mean(boot, axis=0)
    delta = values[:, 0] - values[:, 1]
    low, high = np.percentile(boot[0] - boot[1], [2.5, 97.5])
    row = {
        "subject": subject,
        "comments": np.mean(comments),
        "articles": len(articles),
        "own": values[:, 0].mean(),
        "general": values[:, 1].mean(),
        "advantage": delta.mean(),
        "low": low,
        "high": high,
        "draw_sd": delta.std(),
        "new_author_advantage": np.mean(fresh),
    }
    return row, boot[0] - boot[1]


def halves(votes, n, rng):
    order = rng.permutation(np.sort(votes.article.unique()))
    first = votes.article.isin(order[: len(order) // 2])
    return [scores(votes[k], n) for k in (first, ~first)]


def correlation(own, general, rng):
    """Absolute rank correlation of two axes, corrected for split-half reliability."""
    x = np.stack([*own, *general])
    x = x[:, (x != 0).all(axis=0)]

    def value(x):
        ranks = pd.DataFrame(x.T).rank().to_numpy()
        r = abs(np.corrcoef(ranks.T))
        within = np.sqrt(r[0, 1] * r[2, 3])
        return r[:2, 2:].mean() / within, r[0, 1], r[2, 3]

    boot = [value(x[:, rng.integers(x.shape[1], size=x.shape[1])])[0] for _ in range(300)]
    corrected, a, b = value(x)
    low, high = np.percentile(boot, [2.5, 97.5])
    return {
        "correlation": corrected,
        "correlation_low": low,
        "correlation_high": high,
        "own_reliability": a,
        "general_reliability": b,
    }


def precision(held, sides, old, rng, reps=REPS):
    """Per-sign precision against the frequency of each sign, on the same pairs."""
    n = len(old)
    a, d = (x.astype(float) for x in pair_counts(held, n))
    np.fill_diagonal(a, 0)
    np.fill_diagonal(d, 0)
    usable = np.logical_and.reduce([z != 0 for z in sides.values()])
    w = rng.exponential(size=(reps, n))
    for scope, keep in (("all", True), ("new", ~old)):
        agree, differ = ((x & keep).astype(float) for x in (a > d, a < d))
        for name, z in sides.items():
            z = z * usable
            m = measures(agree, differ, z)
            boot = measures(agree, differ, np.tile(z, (reps, 1)), w)
            active = np.outer(z, z) != 0
            row = {"camps": name, "scope": scope}
            row["pairs"] = int(((agree + differ) * active).sum() / 2)
            for sign in ("agree", "conflict"):
                key = sign + "_precision"
                row[key] = m[key][0]
                row[key + "_low"], row[key + "_high"] = np.percentile(boot[key], [2.5, 97.5])
                share = m["conflict_share"][0]
                row[sign + "_chance"] = share if sign == "conflict" else 1 - share
                row[sign + "_recall"] = m[sign + "_recall"][0]
            yield row


def decide(rows, boots):
    war = rows[0]
    out = {}
    for row, boot in zip(rows[1:], boots[1:], strict=True):
        low, high = np.percentile(boots[0] - boot, [2.5, 97.5])
        out[row["subject"]] = (war["advantage"] - row["advantage"], low, high)
    first = war["advantage"] >= 0.05 and war["low"] > 0
    second = all(gap >= 0.02 and low > 0 for gap, low, _ in out.values())
    reading = "own division" if first and second else "usual specialisation" if first else "none"
    return out, reading


def main():
    votes = read()
    voters = panel(votes[votes.month.between(3, 6)])
    votes = recode(votes, voters)
    past, train = votes[votes.month <= 6], votes[votes.month.between(3, 6)]
    test, n = votes[votes.month >= 7], len(voters)
    known = set(train.author.dropna())
    rows, boots = [], []
    for k, subject in enumerate(SUBJECTS):
        row, boot = advantage(train, test, subject, n, np.random.default_rng([91, k]), known)
        rng = np.random.default_rng([92, k])
        parts = [halves(train[train.subject == s], n, rng) for s in (subject, "general")]
        rows.append({**row, **correlation(*parts, rng)})
        boots.append(boot)
        print(rows[-1], flush=True)
    gaps, reading = decide(rows, boots)
    for row in rows:
        gap = gaps.get(row["subject"], (np.nan,) * 3)
        row.update(zip(("war_minus", "war_minus_low", "war_minus_high"), gap, strict=True))
    old, sides = shared(past, n), {}
    for name in ("war", "general"):
        sides[name] = side(scores(train[train.subject == name], n))
    out = []
    for k, target in enumerate(("war", "general")):
        rng = np.random.default_rng([93, k])
        held = test[test.subject == target]
        out += [{"target": target, **r} for r in precision(held, sides, old, rng)]
    docs = ROOT / "docs" / "research"
    pd.DataFrame(rows).assign(reading=reading, panel=n).to_csv(
        docs / "derstandard-war-axis.csv", index=False, float_format="%.6f"
    )
    pd.DataFrame(out).to_csv(
        docs / "derstandard-war-precision.csv", index=False, float_format="%.6f"
    )
    print(reading, gaps)


if __name__ == "__main__":
    main()
