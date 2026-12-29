"""How far each DerStandard section follows the main division estimated without it."""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import duckdb
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

DATA = Path("data/interim/derstandard")
CACHE = DATA / "align"
YEARS = range(2014, 2022)
MIN_VOTES = 200_000


def prepare():
    """Votes per voter, author, section and year, for people who voted every year."""
    CACHE.mkdir(exist_ok=True)
    out = CACHE / "pairs.parquet"
    if out.exists():
        return
    con = duckdb.connect()
    con.execute("set memory_limit='10GB'; set threads=8; set preserve_insertion_order=false")
    con.execute(f"set temp_directory='{CACHE / 'tmp'}'")

    def source(name):
        return f"read_parquet('{DATA}/{name}/**/*.parquet', hive_partitioning=true)"

    con.execute(f"""create temp table people as select Voter_Id id, row_number() over () - 1 k
        from (select Voter_Id from {source("votes")} where year between 2014 and 2021
              and Voter_Id is not null group by 1 having count(distinct year) = 8)""")
    con.execute(f"""create temp table article as
        select Article_Id, any_value(Topic_1) topic from {source("articles")} group by 1""")
    con.execute(f"""create temp table comment as select c.Comment_Id, any_value(a.topic) topic
        from {source("comments")} c join article a using (Article_Id)
        where a.topic is not null group by 1""")
    parts = []
    for year in YEARS:
        part = CACHE / f"part-{year}.parquet"
        parts.append(part)
        # A voter counts once per comment, as in the earlier studies.
        con.execute(f"""copy (select p.k::int u, q.k::int v, c.topic, {year} as year,
              sum(pos)::int pos, sum(neg)::int neg
            from (select Comment_Id, Voter_Id, any_value(Author_Id) Author_Id,
                         any_value(Pos) pos, any_value(Neg) neg
                  from {source("votes")} where year = {year} and Voter_Id is not null
                  group by 1, 2) w
            join people p on p.id = w.Voter_Id join people q on q.id = w.Author_Id
            join comment c using (Comment_Id)
            where p.k <> q.k and pos + neg = 1 group by all) to '{part}' (format parquet)""")
    files = ", ".join(f"'{p}'" for p in parts)
    con.execute(f"copy (select * from read_parquet([{files}])) to '{out}' (format parquet)")
    for part in parts:
        part.unlink()


def index_pairs(u, v, n):
    """Undirected pair of every row, as positions in the list of distinct pairs."""
    key = np.minimum(u, v).astype(np.int64) * n + np.maximum(u, v)
    pairs, index = np.unique(key, return_inverse=True)
    return pairs, index.astype(np.int32)


def relations(pairs, index, pos, neg, n):
    """Signed undirected ties from posterior means, following the paper's thresholds."""
    p, q = (np.bincount(index, x, len(pairs)) for x in (pos, neg))
    mean = (1 + p) / (3 + p + q)
    sign = np.where(mean > 0.6, 1.0, np.where(mean < 0.4, -1.0, 0.0)) * (p + q >= 3)
    keep = sign != 0
    a, b, s = pairs[keep] // n, pairs[keep] % n, sign[keep]
    return csr_matrix((np.r_[s, s], (np.r_[a, b], np.r_[b, a])), shape=(n, n))


def relocate(w, z, sweeps=200):
    """Flip people while frustration falls. Random halves avoid two neighbours chasing."""
    rng = np.random.default_rng(0)
    field, best = w @ z, None
    for _ in range(sweeps):
        gain = -z * field
        worse = np.flatnonzero(gain > 0)
        if not len(worse):
            break
        flip = worse[rng.random(len(worse)) < 0.5] if len(worse) > 1 else worse
        trial = z.copy()
        trial[flip] *= -1
        moved = w @ trial
        if trial @ moved <= z @ field:
            # Fall back to the single best move, which always improves.
            trial = z.copy()
            trial[worse[np.argmax(gain[worse])]] *= -1
            moved = w @ trial
        z, field = trial, moved
    best = z
    return best, float(z @ field)


def groups(w, seed=0, starts=5):
    """Two groups of low frustration. People without ties get zero."""
    rng = np.random.default_rng(seed)
    active = np.asarray(abs(w).sum(axis=1)).ravel() > 0
    lead = eigsh(w, k=1, which="LA", v0=np.ones(w.shape[0]))[1][:, 0]
    options = [np.where(lead >= 0, 1.0, -1.0)]
    options += [rng.choice([-1.0, 1.0], w.shape[0]) for _ in range(starts)]
    z = max((relocate(w, o) for o in options), key=lambda r: r[1])[0]
    return np.where(active, z, 0.0)


def chance(u, v, pos, neg, n):
    """Expected share of negative votes from the voter's and the author's own rates."""
    votes = pos + neg
    q = neg.sum() / votes.sum()

    def rate(who):
        # Twenty pseudo votes at the average rate steady the least active people.
        return (np.bincount(who, neg, n) + 20 * q) / (np.bincount(who, votes, n) + 20)

    a, b = rate(u).astype(np.float32), rate(v).astype(np.float32)
    return np.clip(a[u] + b[v] - np.float32(q), 0.001, 0.999)


def excess(pairs, index, u, v, pos, neg, n):
    """Ties weighted by agreement beyond both people's rates. Pairs need three votes."""
    votes = pos + neg
    gap = chance(u, v, pos, neg, n) * votes - neg
    weight = np.bincount(index, gap, len(pairs))
    keep = np.bincount(index, votes, len(pairs)) >= 3
    a, b, w = pairs[keep] // n, pairs[keep] % n, weight[keep]
    return csr_matrix((np.r_[w, w], (np.r_[a, b], np.r_[b, a])), shape=(n, n))


def sai(z, u, v, pos, neg):
    """Alignment against sign shuffling, in closed form, and against individual rates."""
    keep = z[u] * z[v] != 0
    u, v, pos, neg = u[keep], v[keep], pos[keep].astype(float), neg[keep].astype(float)
    same, votes = z[u] == z[v], pos + neg
    frustrated = neg[same].sum() + pos[~same].sum()
    q = neg.sum() / votes.sum()
    shuffled = q * votes[same].sum() + (1 - q) * votes[~same].sum()
    p = chance(u, v, pos, neg, len(z))
    expected = (p * votes)[same].sum() + ((1 - p) * votes)[~same].sum()
    return 1 - frustrated / shuffled, 1 - frustrated / expected


def shuffled_groups(z, u, v, pos, neg, draws=10):
    """Largest rate-adjusted alignment when groups are dealt again among equally active people."""
    votes = np.bincount(u, pos + neg, len(z)) + np.bincount(v, pos + neg, len(z))
    known = np.flatnonzero(z)
    band = np.argsort(np.argsort(votes[known])) * 10 // len(known)
    rng, seen = np.random.default_rng(0), []
    for _ in range(draws):
        trial = z.copy()
        for k in range(10):
            who = known[band == k]
            trial[who] = z[rng.permutation(who)]
        seen.append(sai(trial, u, v, pos, neg)[1])
    return max(seen)


STATE = {}


def tie(mask=None, share=None, seed=0):
    """Relations from the selected rows, optionally losing a random share of the votes."""
    f = STATE["frame"]
    pos, neg = f["pos"], f["neg"]
    if share is not None:
        rng = np.random.default_rng(seed)
        pos, neg = rng.binomial(pos, 1 - share), rng.binomial(neg, 1 - share)
    if mask is not None:
        pos, neg = pos * mask, neg * mask
    return build(STATE["pairs"], STATE["index"], f["u"], f["v"], pos, neg)


def build(pairs, index, u, v, pos, neg):
    if STATE["rates"]:
        return excess(pairs, index, u, v, pos, neg, STATE["n"])
    return relations(pairs, index, pos, neg, STATE["n"])


def moved(a, b):
    both = a * b != 0
    share = (a[both] != b[both]).mean()
    return min(share, 1 - share)


def section(k):
    f = STATE["frame"]
    own = f["topic"] == k
    late = f["year"] >= 2018

    def part(m):
        return f["u"][m], f["v"][m], f["pos"][m], f["neg"][m]

    votes = f["pos"] + f["neg"]
    share = votes[own].sum() / votes.sum()
    without = groups(tie(~own))
    volume = groups(tie(share=share, seed=k), seed=k)
    past = groups(tie(~own & ~late))
    full = STATE["full"]
    out, rated = sai(without, *part(own))
    future = sai(past, *part(own & late))
    return {
        "section": STATE["names"][k],
        "votes": int(votes[own].sum()),
        "intensity": f["neg"][own].sum() / votes[own].sum(),
        "small_group": min((without > 0).sum(), (without < 0).sum()) / (without != 0).sum(),
        "sai_with": sai(full, *part(own))[0],
        "rates_with": sai(full, *part(own))[1],
        "rates_volume": sai(volume, *part(own))[1],
        "sai_without": out,
        "rates_without": rated,
        "rates_chance": shuffled_groups(without, *part(own)),
        "sai_future": future[0],
        "rates_future": future[1],
        "rates_late": sai(without, *part(own & late))[1],
        "moved": moved(full, without),
        "moved_volume": moved(full, volume),
    }


def matching(z, other):
    """Balanced agreement of two lines: half means unrelated, whatever the group sizes."""
    both = z * other != 0
    z, other = z[both], other[both]
    hit = ((z[other > 0] > 0).mean() + (z[other < 0] < 0).mean()) / 2
    return max(hit, 1 - hit), both.sum()


def alone(k):
    """Line drawn by one section with a fixed number of votes, against the line of the rest.

    Section -1 is the reference: the same number of votes drawn from every section.
    """
    f = STATE["frame"]
    own = f["topic"] == k if k >= 0 else np.ones(len(f["u"]), bool)
    rest = groups(tie(~own), starts=2) if k >= 0 else STATE["full"]
    votes = f["pos"][own].sum(dtype=np.int64) + f["neg"][own].sum(dtype=np.int64)
    share = min(1.0, STATE["sample"] / votes)
    seen = []
    for seed in range(5):
        rng = np.random.default_rng(seed)
        pos, neg = rng.binomial(f["pos"][own], share), rng.binomial(f["neg"][own], share)
        cast = pos + neg > 0
        u, v = f["u"][own][cast], f["v"][own][cast]
        z = groups(build(*index_pairs(u, v, STATE["n"]), u, v, pos[cast], neg[cast]), seed, 2)
        seen.append(matching(z, rest))
    agree = [x[0] for x in seen]
    return {
        "section": STATE["names"][k] if k >= 0 else "(all sections)",
        "agreement": np.mean(agree),
        "low": min(agree),
        "high": max(agree),
        "people": int(np.mean([x[1] for x in seen])),
    }


def strangers(k):
    """Alignment only in pairs of people who never voted on each other in any other section."""
    f = STATE["frame"]
    own = f["topic"] == k
    z = groups(tie(~own))
    met = np.zeros(len(STATE["pairs"]), bool)
    met[STATE["index"][~own]] = True
    new = own.copy()
    new[own] = ~met[STATE["index"][own]]
    args = [f[c][new] for c in ("u", "v", "pos", "neg")]
    return {
        "section": STATE["names"][k],
        "votes": int(args[2].sum(dtype=np.int64) + args[3].sum(dtype=np.int64)),
        "rates_strangers": sai(z, *args)[1],
        "rates_chance": shuffled_groups(z, *args),
    }


def yearly(job):
    k, year = job
    now = np.flatnonzero(STATE["frame"]["year"] == year)
    f = {c: x[now] for c, x in STATE["frame"].items()}
    own = f["topic"] == k
    if (f["pos"][own] + f["neg"][own]).sum() < 20_000:
        return None
    n, rest = STATE["n"], ~own
    if STATE["equal"]:
        # Same number of votes behind every yearly line, so growth in volume cannot sharpen it.
        votes = (f["pos"][rest] + f["neg"][rest]).sum()
        rng = np.random.default_rng(k)
        for c in ("pos", "neg"):
            f[c] = np.where(rest, rng.binomial(f[c], min(1.0, 2_500_000 / votes)), f[c])
        rest &= f["pos"] + f["neg"] > 0
    pairs, index = index_pairs(f["u"][rest], f["v"][rest], n)
    z = groups(build(pairs, index, *(f[c][rest] for c in ("u", "v", "pos", "neg"))), starts=2)
    args = f["u"][own], f["v"][own], f["pos"][own], f["neg"][own]
    votes = (args[2] + args[3]).sum()
    return {
        "section": STATE["names"][k],
        "year": year,
        "votes": int(votes),
        "intensity": args[3].sum() / votes,
        "small_group": min((z > 0).sum(), (z < 0).sum()) / (z != 0).sum(),
        "sai_without": sai(z, *args)[0],
        "rates_without": sai(z, *args)[1],
    }


def load(by_year):
    """Compact arrays. Sections only need the early and late halves of the period."""
    con = duckdb.connect()
    con.execute("set memory_limit='3GB'; set threads=6; set preserve_insertion_order=false")
    con.execute(f"set temp_directory='{CACHE / 'tmp'}'")
    path = CACHE / "pairs.parquet"
    names = [
        r[0] for r in con.execute(f"select distinct topic from '{path}' order by 1").fetchall()
    ]
    con.execute(
        "create temp table code as select unnest(?) topic, unnest(range(?)) k", [names, len(names)]
    )
    period = "year" if by_year else "case when year >= 2018 then 2018 else 2014 end"
    frame = con.execute(
        f"""select u, v, k::tinyint topic, ({period})::smallint as year,
        sum(pos)::smallint pos, sum(neg)::smallint neg
        from '{path}' join code using (topic) group by 1, 2, 3, 4"""
    ).fetchnumpy()
    return names, {c: np.asarray(x) for c, x in frame.items()}


def overall(z, f):
    """Global alignment, without the per person rates that need much more memory."""
    same = z[f["u"]] == z[f["v"]]
    keep = (z[f["u"]] != 0) & (z[f["v"]] != 0)
    counts = [
        int(f[c][keep & m].sum(dtype=np.int64)) for m in (same, ~same) for c in ("pos", "neg")
    ]
    ps, ns, pd_, nd = counts
    q = (ns + nd) / sum(counts)
    return 1 - (ns + pd_) / (q * (ps + ns) + (1 - q) * (pd_ + nd))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["prepare", "sections", "alone", "strangers", "years"])
    parser.add_argument("--out", default="docs/research")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--ties", choices=["paper", "rates"], default="paper")
    parser.add_argument("--equal", action="store_true", help="years: thin to equal volume")
    args = parser.parse_args()
    STATE.update(rates=args.ties == "rates", equal=args.equal, sample=400_000)
    prepare()
    if args.part == "prepare":
        print(
            duckdb.sql(
                f"""select topic, sum(pos + neg) votes, count(*) as rows
                from '{CACHE / "pairs.parquet"}' group by 1 order by 2 desc"""
            ).df()
        )
        return
    names, frame = load(args.part == "years")
    code = frame["topic"]
    n = int(max(frame["u"].max(), frame["v"].max())) + 1
    STATE.update(frame=frame, names=names, n=n)
    size = np.bincount(code, frame["pos"] + frame["neg"])
    chosen = np.flatnonzero(size >= MIN_VOTES)
    if args.part in ("alone", "strangers"):
        STATE["pairs"], STATE["index"] = index_pairs(frame["u"], frame["v"], n)
        if args.part == "alone":
            STATE["full"] = groups(tie())
    if args.part == "sections":
        STATE["pairs"], STATE["index"] = index_pairs(frame["u"], frame["v"], n)
    if args.part == "sections":
        w = tie()
        STATE["full"] = groups(w)
        z = STATE["full"]
        print("people", (z != 0).sum(), "ties", w.nnz // 2, "positive", (w.data > 0).mean())
        print("larger group", max((z > 0).sum(), (z < 0).sum()) / (z != 0).sum())
        print("global SAI", overall(z, frame))
    with ProcessPoolExecutor(args.workers, mp_context=get_context("fork")) as pool:
        if args.part == "sections":
            rows = list(pool.map(section, chosen))
        elif args.part == "alone":
            rows = list(pool.map(alone, [-1, *chosen]))
        elif args.part == "strangers":
            rows = list(pool.map(strangers, chosen))
        else:
            jobs = [(k, y) for y in YEARS for k in chosen]
            rows = [r for r in pool.map(yearly, jobs) if r]
    result = pd.DataFrame(rows)
    suffix = "-equal" if args.equal else ""
    name = f"derstandard-align-{args.ties}-{args.part}{suffix}.csv"
    result.to_csv(f"{args.out}/{name}", index=False, float_format="%.6f")
    print(result.round(4).to_string())


if __name__ == "__main__":
    main()
