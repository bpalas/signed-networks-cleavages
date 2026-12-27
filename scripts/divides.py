"""When polarization changes, do the divides change too? Strength and sides, measured apart.

A division has a strength, how many more points of agreement there are inside a side than across,
and its sides, who is on each one. A polarization index only sees the first. For any two groups of
votes this module gives how much the strength changes, as a factor, and `kept`: the share of one
division that the sides of the other still explain, from 0 to 1. The two groups can be two dates of
a topic or two topics of the same date.

Model. Once the mean agreement and the tendency of each person are out, the relation of two people
is strength * u_i * u_j, with u of mean square one. The three edges of a triangle multiply to
strength ** 3. If they come from different articles their errors are independent, so noise neither
adds strength nor makes two divisions look different. Two edges of one group and one of the other
give what both divisions share.

The strength also moves because other matters are voted on. The first half of a window against the
second one tells how much, and only a change larger than that counts as a sure one.

    python -m scripts.divides download   # votes of the US Senate, from its first congress to the 100th
    python -m scripts.divides map        # changes between consecutive windows, by system and topic
    python -m scripts.divides years      # DerStandard, every pair of years and of topics
    python -m scripts.divides distances  # the same senators two, four and eight years later
    python -m scripts.divides summary
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import replace
from itertools import combinations, pairwise, repeat

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.stats import rankdata, spearmanr
from scipy.stats import t as student
from signed_roles import sources
from signed_roles.paths import DATA_RAW, ROOT

from scripts import layer_bench as bench
from scripts import reach_change as rc
from scripts.vote_replication import united_nations

OUT = ROOT / "docs/research/experiments/10-divides"
PARTS, FOLDS = 3, 20
LEAST_KEPT = 0.8  # "stable" moves the gap between the sides by less than a fifth
SIZE = 0.05  # of each one-sided test, so the intervals are of 90 %
MARGIN = student.ppf(1 - SIZE, FOLDS - 1)  # standard errors at each side of an estimate
DRAWS = 2000  # of whole decades or years, for the averages of many changes
CELLS = {
    ("stable", "stable"): "persistence",
    ("stable", "changes"): "realignment",
    ("changes", "stable"): "activation or weakening",
    ("changes", "changes"): "joint transformation",
}
LEAST_PEOPLE, LEAST_ARTICLES = 15, 30
# Votes that a person needs in both windows, and random divisions in thirds that are averaged.
SYSTEMS = {
    "senate": (20, 6),
    "un": (10, 12),
    "ep": (10, 4),
    "chile": (6, 24),
    "birdwatch": (6, 8),
    "movielens": (20, 2),
}


# ---------------------------------------------------------------- triangles


def arrange(votes, people):
    """Votes as comments by people, and the article of every comment. Articles keep their order."""
    votes = votes.take(np.isin(votes.actor, people))
    row, items = pd.factorize(votes.item)
    at = row, np.searchsorted(people, votes.actor)
    x = csr_matrix((votes.sign.astype(np.float32), at), (len(items), len(people)))
    article = votes.group[np.unique(row, return_index=True)[1]]
    return x, np.unique(article, return_inverse=True)[1]


def blocks(size, parts):
    """Consecutive blocks. The articles are in order of date, and near ones may speak of the same."""
    return np.arange(size) * parts // size


def covotes(x):
    return np.stack([bench.gram(x), bench.gram(abs(x))])


def division(signed, count):
    """Relations without the mean agreement or individual tendencies, and the pairs seen."""
    s, seen = rc.relations(signed, count)
    return rc.without_tendency(s, seen), seen


def mean_triangle(paths, edges):
    """Mean over the triangles seen, for the three ways of taking the third edge."""
    third = edges[2], edges[0], edges[1]
    return np.mean(
        [
            (p * x).sum(dtype=float) / max((q * seen).sum(dtype=float), 1)
            for (p, q), (x, seen) in zip(paths, third, strict=True)
        ]
    )


def moments(groups, people, splits=1, seed=0):
    """Mean triangle with two edges of group k and one of group m, for every k and m.

    First axis: everything, and then every fold left out. A fold takes away a block of articles and
    some people at the same time, because both are samples.
    """
    rng = np.random.default_rng(seed)
    crowd = rng.permutation(len(people)) % FOLDS
    tables = [arrange(g, people) for g in groups]
    total = np.zeros((1 + FOLDS, len(groups), len(groups)))
    for _ in range(splits):
        ready = []
        for x, article in tables:
            fold = blocks(article.max() + 1, FOLDS)
            part = np.empty(len(fold), int)
            part[np.lexsort((rng.random(len(fold)), fold))] = np.arange(len(fold)) % PARTS
            part, fold = part[article], fold[article]
            ready.append((x, part, fold, [covotes(x[part == p]) for p in range(PARTS)]))
        for out in range(-1, FOLDS):
            keep = np.flatnonzero(crowd != out)
            edges = []
            for x, part, fold, whole in ready:
                less = [covotes(x[(part == p) & (fold == out)]) for p in range(PARTS)]
                votes = [(w - s)[:, keep][:, :, keep] for w, s in zip(whole, less, strict=True)]
                edges.append([division(*v) for v in votes])
            paths = [
                [(a @ b, m @ n) for (a, m), (b, n) in ((e[0], e[1]), (e[1], e[2]), (e[2], e[0]))]
                for e in edges
            ]
            total[out + 1] += [[mean_triangle(p, e) for e in edges] for p in paths]
    return total / splits


def strength(total):
    return np.cbrt(np.einsum("rkk->rk", total))


def kept(total):
    """Share of a division that the sides of another one explain, the squared likeness of both."""
    b = strength(total)
    one = total / (b[:, :, None] ** 2 * b[:, None])
    return (one + one.transpose(0, 2, 1)) / 2


def error(draws):
    """Standard error of the first row from the others, which leave one fold out."""
    rest = draws[1:]
    return np.sqrt((FOLDS - 1) / FOLDS * ((rest - rest.mean(axis=0)) ** 2).sum(axis=0))


def interval(draws):
    wide = MARGIN * error(draws)
    return draws[0], draws[0] - wide, draws[0] + wide


# ---------------------------------------------------------------- changes


def reading(low, high, limit, both):
    """Stable if the interval is inside the margin, a change if it is outside, else unknown."""
    if low > limit and (high < -limit or not both):
        return "stable"
    return "changes" if high < limit or (both and low > -limit) else "unknown"


def change(total, k=0, m=1):
    """From group k to group m: factor of strength and share kept, if both have a division."""
    b = strength(total)
    row = {"strength_from": b[0, k], "strength_to": b[0, m]}
    if min(b[:, k].min(), b[:, m].min()) <= 0:
        return row
    force, sides = interval(np.log(b[:, m] / b[:, k])), interval(kept(total)[:, k, m])
    row |= dict(zip(("factor", "factor_low", "factor_high"), np.exp(force), strict=True))
    return row | dict(zip(("kept", "kept_low", "kept_high"), sides, strict=True))


def common(groups, least, most=1000):
    """People with enough votes in every group, at most the thousand with most in the lowest one."""
    count = [pd.Series(v.actor).value_counts() for v in groups]
    low = pd.concat(count, axis=1, join="inner").min(axis=1).sort_index()
    return np.sort(low[low >= least].nlargest(most).index.to_numpy())


def halves(votes, parts=2 * FOLDS):
    """A window in two halves of alternate blocks, between which nothing changes.

    With two parts they are its first and its second half, which differ in what was voted.
    """
    article = np.unique(votes.group, return_inverse=True)[1]
    side = blocks(article.max() + 1, parts)[article] % 2
    return votes.take(side == 0), votes.take(side == 1)


INSIDE = {"control": 2 * FOLDS, "agenda": 2}  # blocks that make the two halves of a window


def articles(groups):
    return [len(np.unique(v.group)) for v in groups]


def compare(job):
    """One change, without a result if there are too few people or articles."""
    first, second, people, splits, row = job
    size = articles([first, second])
    row |= {"people": len(people), "articles_from": size[0], "articles_to": size[1]}
    if len(people) < LEAST_PEOPLE or min(size) < LEAST_ARTICLES:
        return row
    return row | change(moments([first, second], people, splits))


def noise(d):
    """Error of the changes of strength, in logs."""
    return np.log(d.factor_high / d.factor_low) / 2 / MARGIN


def swing(d):
    """Variance that what is voted adds to a change between two windows, in logs.

    It comes from the first half of a window against the second one, without their error. The mean
    of two halves moves half as much as each of them, so two whole windows differ half as much.
    """
    return max((np.log(d.factor) ** 2).mean() - (noise(d) ** 2).mean(), 0) / 2 if len(d) else 0


def placed(d):
    """Widen the interval of the strength with the agenda and give every change its cell.

    A change is sure if that interval leaves out the same strength.
    """
    seen, limit = d.factor.notna(), np.log(LEAST_KEPT)
    extra = swing(d[seen & (d.kind == "agenda")]) * (d.kind == "change")
    log, wide = np.log(d.factor), MARGIN * np.sqrt(noise(d) ** 2 + extra)
    force = [reading(*x, limit, True) for x in zip(log - wide, log + wide, strict=True)]
    sides = [reading(*x, LEAST_KEPT, False) for x in zip(d.kept_low, d.kept_high, strict=True)]
    cell = [CELLS.get(x, "undetermined") for x in zip(force, sides, strict=True)]
    none = np.where(d.strength_from.notna(), "no division", "few data")
    d = d.assign(factor_low=np.exp(log - wide), factor_high=np.exp(log + wide))
    d = d.assign(sure=np.abs(log) > wide, force=force, sides=sides)
    return d.assign(cell=np.where(seen, cell, none))


# ---------------------------------------------------------------- systems


def sittings():
    """Day of every resolution of the bench, because the UN votes many related ones in a day."""
    votes = united_nations(1980, 2019, whole=True).dropna(subset=["choice"])
    return pd.factorize(votes.drop_duplicates("event").date, sort=True)[0]


def jobs(system):
    """Every change between consecutive windows, and the two halves of each window as control."""
    least, splits = SYSTEMS[system]
    day, found = sittings() if system == "un" else None, []
    for name, layers in bench.windows(system):
        if day is not None:
            layers = {k: replace(v, group=day[v.group]) for k, v in layers.items()}
        together = {"all": bench.concat(list(layers.values()))}
        found.append((name, together if system == "movielens" else together | layers))
    for (start, now), (end, after) in pairwise(found):
        for topic in sorted(now.keys() & after.keys()):
            row = {"system": system, "kind": "change", "topic": topic, "from": start, "to": end}
            pair = now[topic], after[topic]
            yield *pair, common(pair, least), splits, row
    for name, layers in found:
        for topic, votes in layers.items():
            row = {"system": system, "kind": "control", "topic": topic, "from": name, "to": name}
            pair = halves(votes)
            yield *pair, common(pair, least), splits, row


SENATE = range(1, 101)  # 101 to 114 are kept for other questions and 115 to 117 were used before
VOTEVIEW = "https://voteview.com/static/data/out"
CONTESTED = 0.025  # least share of the losing side, the usual one for these votes
AHEAD = (1, 2, 4)  # congresses, of two years each


def file(chamber, number, kind):
    return f"{chamber}{number:03d}_{kind}.csv"


def download(chamber, numbers):
    """Fetch every file once with four connections and a client name that says nothing of us."""
    sources.USER_AGENT = "research-data-client/1.0"

    def get(item):
        name = file(chamber, *item)
        for attempt in range(3):
            try:
                note = "Voteview, Lewis et al. · https://voteview.com"
                return sources.fetch(f"{VOTEVIEW}/{item[1]}/{name}", "voteview", name, note)
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))

    with ThreadPoolExecutor(4) as pool:
        kinds = ("members", "rollcalls", "votes")
        return list(pool.map(get, [(n, k) for n in numbers for k in kinds]))


def congress(chamber, number):
    """Contested votes. Those of a day go together, like the ones of an article.

    People keep their identity when they change party, which gives them another ICPSR code. The
    positions of the president are left out.
    """
    use = {
        "members": ["chamber", "icpsr", "bioguide_id"],
        "rollcalls": ["rollnumber", "date"],
        "votes": ["rollnumber", "icpsr", "cast_code"],
    }
    member, call, vote = (
        pd.read_csv(DATA_RAW / "voteview" / file(chamber, number, k), usecols=c)
        for k, c in use.items()
    )
    member = member[member.chamber != "President"].drop_duplicates("icpsr")
    code = member.bioguide_id.str.extract(r"^([A-Z])(\d+)$")
    person = code[0].map(ord, na_action="ignore") * 10**6 + code[1].astype(float)
    member["actor"] = person.fillna(-member.icpsr).astype(int)
    call = call.dropna(subset=["date"])
    call["day"] = pd.to_datetime(call.date).rank(method="dense").astype(int)
    vote["sign"] = np.select([vote.cast_code.between(1, 3), vote.cast_code.between(4, 6)], [1, -1])
    vote = vote[vote.sign != 0].merge(member[["icpsr", "actor"]]).merge(call[["rollnumber", "day"]])
    vote = vote.drop_duplicates(["rollnumber", "actor"])
    yes = (vote.sign > 0).groupby(vote.rollnumber).transform("mean")
    vote = vote[np.minimum(yes, 1 - yes) >= CONTESTED]
    columns = vote.rollnumber, vote.actor, vote.sign.astype(np.int8), vote.day
    return bench.Votes(*(c.to_numpy() for c in columns))


def congress_change(job):
    """From one congress to the next one, or between two halves of the same one."""
    chamber, kind, n = job
    least, splits = SYSTEMS["senate"]
    now, end = congress(chamber, n), n + (kind == "change")
    pair = (now, congress(chamber, end)) if kind == "change" else halves(now, INSIDE[kind])
    row = {"system": {"S": "senate", "H": "house"}[chamber], "kind": kind, "topic": "all"}
    row |= {"from": str(1787 + 2 * n), "to": str(1787 + 2 * end)}
    return compare((*pair, common(pair, least), splits, row))


def congress_distances(job):
    """Several distances from one congress, always with the people who vote in all of them."""
    chamber, n = job
    least, splits = SYSTEMS["senate"]
    groups = [congress(chamber, n + k) for k in (0, *AHEAD)]
    people = common(groups, least)
    if len(people) < LEAST_PEOPLE or min(articles(groups)) < LEAST_ARTICLES:
        return []
    total = moments(groups, people, splits)
    row = {"from": 1787 + 2 * n, "people": len(people)}
    return [row | {"years": 2 * k} | change(total, 0, i) for i, k in enumerate(AHEAD, 1)]


def distances(chamber, numbers):
    first = [(chamber, n) for n in numbers[: -max(AHEAD)]]
    with ProcessPoolExecutor(8) as pool:
        found = pool.map(congress_distances, first, chunksize=2)
        return pd.DataFrame([r for rows in found for r in rows])


def congresses(chamber, numbers):
    found = [(chamber, "change", n) for n in numbers[:-1]]
    found += [(chamber, kind, n) for kind in INSIDE for n in numbers]
    with ProcessPoolExecutor(8) as pool:
        return placed(pd.DataFrame(pool.map(congress_change, found, chunksize=2)))


# ---------------------------------------------------------------- DerStandard

START = range(8, 105, 12)  # years from September to August, in months since January 2013
SECTIONS = {"inland": "domestic", "panorama": "domestic", "international": "international"}
SECTIONS |= {"wirtschaft": "economy", "sport": "sport", "web": "web"}


def year_name(start):
    return f"{2013 + start // 12}-{14 + start // 12}"


def forum(start, people):
    """Votes of a year by topic, on articles opened that year."""
    topic_of = np.array([SECTIONS[t] for t in rc.TOPICS])
    parts, base = {k: [] for k in SECTIONS.values()}, 0
    for m in range(start, start + 12):
        size = np.diff(rc.read(rc.FOLDER, m, "offset"))
        voter = rc.read(rc.FOLDER, m, "voter")
        ok = np.isin(voter, people) & np.repeat(rc.fresh(m, start), size)
        comment = np.repeat(np.arange(len(size)), size)[ok]
        article = rc.read(rc.FOLDER, m, "article")[comment]
        votes = bench.Votes(comment + base, voter[ok], rc.read(rc.FOLDER, m, "sign")[ok], article)
        topic = topic_of[rc.read(rc.FOLDER, m, "topic")[comment]]
        for k, part in parts.items():
            part.append(votes.take(topic == k))
        base += len(size)
    return {k: bench.concat(p) for k, p in parts.items()}


def every_pair(job):
    """All the changes among several groups of votes of the same people."""
    names, groups, people, row = job
    total = moments(groups, people)
    size = articles(groups)
    row |= {"people": len(people)}
    return [
        row
        | {"from": names[k], "to": names[m], "articles_from": size[k], "articles_to": size[m]}
        | change(total, k, m)
        for k, m in combinations(range(len(names)), 2)
    ]


def years():
    """The thousand people with most votes in their least active year, always the same ones."""
    people, _ = rc.same_people([range(a, a + 12) for a in START])
    names = [year_name(a) for a in START]
    with ProcessPoolExecutor(4) as pool:
        tables = list(pool.map(forum, START, repeat(people)))
    topics = list(tables[0])
    row = {"system": "derstandard"}
    across = [
        (names, [t[k] for t in tables], people, row | {"kind": "change", "topic": k})
        for k in topics
    ]
    inside = [
        (topics, list(t.values()), people, row | {"kind": "topics", "topic": n})
        for n, t in zip(names, tables, strict=True)
    ]
    same = [
        (*halves(t[k], parts), people, 1, row | {"kind": kind, "topic": k, "from": n, "to": n})
        for kind, parts in INSIDE.items()
        for n, t in zip(names, tables, strict=True)
        for k in topics
    ]
    with ProcessPoolExecutor(7) as pool:
        pairs, same = pool.map(every_pair, across + inside), pool.map(compare, same)
        return placed(pd.DataFrame([r for p in pairs for r in p] + list(same)))


# ---------------------------------------------------------------- output


def resampled(values, block, measure):
    """A measure of a table with the 95 % interval of drawing whole blocks of rows."""
    rng, code = np.random.default_rng(0), pd.factorize(block)[0]
    rows = [np.flatnonzero(code == c) for c in range(code.max() + 1)]
    out = [
        measure(
            values.iloc[np.concatenate([rows[c] for c in rng.integers(0, len(rows), len(rows))])]
        )
        for _ in range(DRAWS)
    ]
    return measure(values), *np.nanquantile(out, [0.025, 0.975])


def weaker(d):
    return d[["strength_from", "strength_to"]].min(axis=1)


def by_strength(d):
    """Rank correlation between the strength at the first date and the share that is kept."""
    return spearmanr(d.strength_from, d.kept)[0]


def inside_topics(d):
    """The same with every topic ranked apart, so that it does not compare topics."""
    return d.groupby("topic")[["strength_from", "kept"]].rank().corr().iloc[0, 1]


def by_jump(d):
    """The same with the size of the change, among changes with a like weaker strength."""
    rank = [rankdata(v) for v in (weaker(d), np.abs(np.log(d.factor)), d.kept)]
    base = np.column_stack([np.ones(len(d)), rank[0]])
    size, stay = (v - base @ np.linalg.lstsq(base, v, rcond=None)[0] for v in rank[1:])
    return np.corrcoef(size, stay)[0, 1]


def alike(d):
    """Pairs of dates with about the same strength, as far as can be told."""
    return d[d.factor.between(LEAST_KEPT, 1 / LEAST_KEPT)]


def wear(d):
    """Share of the division lost between the shortest and the longest distance."""
    near, far = (d.kept[d.years == 2 * k].mean() for k in (min(AHEAD), max(AHEAD)))
    return near - far


def by_distance(d):
    """Mean share kept at every distance, in all the pairs and in those of about equal strength."""
    rows = []
    for (system, topic, years), g in d.groupby(["system", "topic", "years"], sort=False):
        row = {"system": system, "topic": topic, "years": years, "pairs": len(g)}
        row |= {"kept": g.kept.mean(), "pairs_alike": len(alike(g))}
        rows.append(row | {"kept_alike": alike(g).kept.mean()})
    return pd.DataFrame(rows)


def neighbours(d):
    """Changes between consecutive windows. The forum also has all the other pairs of years."""
    names = [year_name(a) for a in START]
    near = (d["from"] + " " + d.to).isin([f"{a} {b}" for a, b in pairwise(names)])
    return d[d.kind.isin(INSIDE) | (d.kind == "change") & ((d.system != "derstandard") | near)]


def block(d):
    """What is drawn whole: the decades of a chamber, and the years of the forum."""
    return d["from"].astype(int) // 10 if d["from"].str.isdigit().all() else d["from"]


def summarise(d):
    """What happens to the sides when the strength changes, and where they are lost, by system."""
    rows = []
    for (system, kind), g in neighbours(d).groupby(["system", "kind"], sort=False):
        seen = g[g.factor.notna()]
        inside = d[(d.system == system) & (d.kind == "agenda") & d.factor.notna()]
        sure, sides = seen.sure, ("stable", "changes", "unknown")
        row = {"system": system, "kind": kind, "comparisons": len(g), "measured": len(seen)}
        known = np.exp(np.sqrt(2 * swing(inside))) if len(inside) else np.nan
        row |= {"swing": known, "changes": sure.sum()}
        row |= {f"sides_{k}": (seen.sides[sure] == k).sum() for k in sides}
        if kind == "agenda":  # the same rule here, where the difference has twice the variance
            wide = MARGIN * np.sqrt(noise(seen) ** 2 + 2 * swing(inside))
            row["beyond"] = (np.abs(np.log(seen.factor)) > wide).mean()
        row |= {"kept_all": seen.kept.mean(), "kept_otherwise": seen.kept[~sure].mean()}
        if len(inside) and len(seen):
            measures = {"often": (sure, np.mean), "kept_then": (seen.kept[sure], np.mean)}
            measures |= {"by_strength": (seen, by_strength), "by_jump": (seen, by_jump)}
            measures |= {"inside_topics": (seen, inside_topics)}
            for name, (values, measure) in measures.items():
                found = resampled(values, block(seen.loc[values.index]), measure)
                row |= dict(zip((name, f"{name}_low", f"{name}_high"), found, strict=True))
        row |= {cell: (g.cell == cell).sum() for cell in (*CELLS.values(), "undetermined")}
        rows.append(row)
    return pd.DataFrame(rows)


def thirds(d):
    """Mean share kept in every third of the changes, by first strength and by size of the jump."""
    rows = []
    values = {"strength": d.strength_from, "jump": np.exp(np.abs(np.log(d.factor)))}
    for name, value in values.items():
        third = pd.qcut(value, 3, labels=["low", "middle", "high"])
        for k, g in d.groupby(third, observed=True):
            row = {"by": name, "third": k, "changes": len(g), "value": value[g.index].mean()}
            rows.append(row | {"kept": g.kept.mean()})
    return pd.DataFrame(rows)


ERAS = (1789, 1867, 1933, 1989)


def eras(d):
    """The changes of a chamber in each stretch of its history."""
    rows, start = [], pd.cut(d["from"].astype(int), [*ERAS, 9999], right=False, labels=ERAS)
    for since, g in d.groupby(start, observed=True):
        row = {"since": since, "changes": len(g), "sure": g.sure.sum(), "kept": g.kept.mean()}
        row |= {"kept_then": g.kept[g.sure].mean(), "by_strength": by_strength(g)}
        rows.append(row)
    return pd.DataFrame(rows)


def write(name, d):
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / name, index=False, float_format="%.4f")


def main(command, *names):
    began = time.time()
    if command == "download":
        download("S", SENATE)
    elif command == "map":
        for name in names or SYSTEMS:
            if name == "senate":
                found = congresses("S", SENATE)
            else:
                with ProcessPoolExecutor(8) as pool:
                    found = placed(pd.DataFrame(pool.map(compare, jobs(name))))
            write(f"map-{name}.csv", found)
            print(f"{name}: {time.time() - began:.0f} s", flush=True)
    elif command == "years":
        write("map-derstandard.csv", years())
    elif command == "distances":
        found = distances("S", SENATE)
        write("distances-senate.csv", found)
        for name, g in (("all", found), ("alike", alike(found))):
            print("wear", name, np.round(resampled(g, g["from"] // 10, wear), 3))
    elif command == "summary":
        files = [OUT / f"map-{name}.csv" for name in ("derstandard", *SYSTEMS)]
        d = pd.concat([pd.read_csv(f, dtype={"from": str, "to": str}) for f in files])
        if d.sure.isna().any():
            raise ValueError("A table comes from an older version of this program")
        write("summary.csv", summarise(d))
        print(summarise(d).round(2).T.to_string())
        near = neighbours(d)[lambda x: (x.kind == "change") & x.factor.notna()]
        groups = near[near.system.isin(["senate", "derstandard"])].groupby("system", sort=False)
        found = pd.concat([thirds(g).assign(system=k) for k, g in groups])
        write("thirds.csv", found[["system", *found.columns[:-1]]])
        print(found.round(2).to_string(index=False))
        found = eras(near[near.system == "senate"])
        write("eras-senate.csv", found)
        print(found.round(2).to_string(index=False))
        forum = d[(d.system == "derstandard") & (d.kind == "change")]
        forum = forum.assign(years=forum.to.str[:4].astype(int) - forum["from"].str[:4].astype(int))
        senate = pd.read_csv(OUT / "distances-senate.csv").assign(system="senate", topic="all")
        far = by_distance(pd.concat([senate, forum, forum.assign(topic="all")]))
        write("distances.csv", far)
        for name in ("kept", "kept_alike"):
            print(far.pivot(index=["system", "topic"], columns="years", values=name).round(2))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main(*sys.argv[1:])
