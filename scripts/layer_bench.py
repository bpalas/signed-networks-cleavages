"""Quick bench: topics as layers, classic classification metrics, about a minute per dataset.

Exploratory screening, not a confirmatory protocol. Every score comes from window t and is
evaluated on the items of window t + 1. Thresholds and logistic weights come from the previous
transition (t - 1 to t), so the first transition is never reported. Only aggregates are written.

    python -m scripts.layer_bench derstandard un ep birdwatch movielens chile
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from itertools import chain
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.stats import rankdata
from signed_roles.paths import DATA_INTERIM, DATA_RAW, ROOT

OUT = ROOT / "docs/research/experiments/06-layers"
PANEL = 1000  # most active actors of the training window
CAP = 100_000  # evaluated pairs per cell
WORKERS = 3  # about 1 GB each for DerStandard
SOLO = ["past", "tendency", "own", "others", "all", "rank5", "neighbours"]
# Each rung adds one idea: no axis, one shared axis, several axes, topic layers.
BASE = ["past", "tendency", "neighbours"]
LADDER = {
    "logit_base": BASE,
    "logit_axis": [*BASE, "all"],
    "logit_rank5": [*BASE, "all", "rank5"],
    "logit_layers": [*BASE, "all", "rank5", "own", "others", "own_past", "own_neighbours"],
}
CACHE = DATA_INTERIM / "layers"  # ignored by Git, individual votes never leave it
KEYS = ("item", "actor", "sign", "group")


@dataclass
class Votes:
    """Signed votes of one layer in one window. A group (article, tweet) is sampled whole."""

    item: np.ndarray
    actor: np.ndarray
    sign: np.ndarray
    group: np.ndarray

    def take(self, mask):
        return Votes(*(getattr(self, k)[mask] for k in KEYS))

    def __len__(self):
        return len(self.item)


def concat(parts):
    return Votes(*(np.concatenate([getattr(p, k) for p in parts]) for k in KEYS))


def sample(votes, budget, rng):
    """Whole groups in random order until the vote budget is reached. Groups are dense codes."""
    size = np.bincount(votes.group)
    order = rng.permutation(len(size))
    keep = np.zeros(len(size), bool)
    keep[order[: np.searchsorted(np.cumsum(size[order]), budget) + 1]] = True
    return votes.take(keep[votes.group])


# ---------------------------------------------------------------- matrices and scores


def table(votes, panel):
    column = np.searchsorted(panel, votes.actor)
    ok = panel[np.minimum(column, len(panel) - 1)] == votes.actor
    row, items = pd.factorize(votes.item[ok])
    x = csr_matrix((votes.sign[ok].astype(np.float32), (row, column[ok])), (len(items), len(panel)))
    return x


def gram(x):
    out = np.asarray((x.T @ x).todense(), dtype=np.float32)
    np.fill_diagonal(out, 0)
    return out


def similarity(x, centre):
    """Co-vote matrix. Votes are centred by item so that popular items carry no signal."""
    if centre:
        size = np.diff(x.indptr)
        mean = np.asarray(x.sum(axis=1)).ravel() / np.maximum(size, 1)
        x = csr_matrix((x.data - np.repeat(mean, size), x.indices, x.indptr), x.shape)
    return gram(x)


def spectral(s, rank=1):
    """Pair scores from the leading eigenvectors of the degree-regularised matrix."""
    degree = np.abs(s).sum(axis=0)
    if (degree > 0).sum() < rank + 3:
        return np.zeros_like(s)
    d = 1 / np.sqrt(degree + degree.mean())
    values, vectors = eigsh(s * d[:, None] * d, k=rank, which="LA", v0=np.ones(len(s)))
    return (vectors * np.maximum(values, 0)) @ vectors.T


def neighbours(s):
    """Signed two-step paths over the geometric mean of the degrees."""
    a = np.sign(s)
    degree = np.sqrt(np.maximum(np.abs(a).sum(axis=0), 1))
    return (a @ a) / degree / degree[:, None]


def scale(score, upper):
    # Spread over every panel pair, never only the pairs observed in the test window.
    spread = score[upper].std()
    return score / spread if spread > 0 else score


# ---------------------------------------------------------------- classic metrics


def auc(y, score, weights=None):
    """Area under the ROC curve. Ties count one half. Optional weights, one row per draw."""
    if weights is None:
        pos = y > 0
        n, m = pos.sum(), (~pos).sum()
        return (rankdata(score)[pos].sum() - n * (n + 1) / 2) / (n * m)
    order = np.argsort(score, kind="stable")
    start = np.flatnonzero(np.r_[True, np.diff(score[order]) != 0])
    w, pos = weights[:, order], y[order] > 0
    p = np.add.reduceat(w * pos, start, axis=1)
    q = np.add.reduceat(w * ~pos, start, axis=1)
    below = np.cumsum(q, axis=1) - q / 2
    return (p * below).sum(axis=1) / (p.sum(axis=1) * q.sum(axis=1))


def average_precision(y, score):
    """Average precision for conflicts, ranked from the lowest score."""
    order = np.argsort(score, kind="stable")
    s, hit = score[order], (y[order] < 0).astype(float)
    last = np.flatnonzero(np.r_[np.diff(s) != 0, True])
    found = np.cumsum(hit)[last]
    return float(np.sum(np.diff(np.r_[0, found]) * found / (last + 1)) / hit.sum())


def report(tp, fp, fn, tn):
    """Positive class: agreement. Arrays are accepted."""
    tp, fp, fn, tn = (np.asarray(v, float) for v in (tp, fp, fn, tn))
    with np.errstate(divide="ignore", invalid="ignore"):
        pa, pc = np.nan_to_num(tp / (tp + fp)), np.nan_to_num(tn / (tn + fn))
        ra, rc = tp / (tp + fn), tn / (tn + fp)
        fa, fc = np.nan_to_num(2 * pa * ra / (pa + ra)), np.nan_to_num(2 * pc * rc / (pc + rc))
        root = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        mcc = np.nan_to_num((tp * tn - fp * fn) / root)
    return {
        "precision_agree": pa,
        "precision_conflict": pc,
        "recall_agree": ra,
        "recall_conflict": rc,
        "f1_macro": (fa + fc) / 2,
        "balanced_accuracy": (ra + rc) / 2,
        "mcc": mcc,
    }


def confusion(y, score, cut):
    up = score > cut
    return (up & (y > 0)).sum(), (up & (y < 0)).sum(), (~up & (y > 0)).sum(), (~up & (y < 0)).sum()


def best_cut(y, score):
    """Threshold with the highest macro F1 among 200 quantiles of the previous transition."""
    cuts = np.unique(np.quantile(score, np.linspace(0, 1, 201)))
    pos, neg = np.sort(score[y > 0]), np.sort(score[y < 0])
    fn, tn = np.searchsorted(pos, cuts, "right"), np.searchsorted(neg, cuts, "right")
    return cuts[np.argmax(report(len(pos) - fn, len(neg) - tn, fn, tn)["f1_macro"])]


def logistic(x, y, ridge=1e-3):
    """Logistic regression with balanced classes."""
    x = np.c_[np.ones(len(x)), x]
    w = np.where(y > 0, 0.5 / (y > 0).mean(), 0.5 / (y < 0).mean()) / len(y)

    def loss(b):
        z = y * (x @ b)
        grad = -(x.T @ (w * y / (1 + np.exp(np.clip(z, -50, 50)))))
        penalty = np.r_[0, b[1:]]
        return (w * np.logaddexp(0, -z)).sum() + ridge * penalty @ penalty / 2, grad + (
            ridge * penalty
        )

    return minimize(loss, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B").x


# ---------------------------------------------------------------- datasets


def codes(frame, layers):
    """Tidy frame with integer codes: window, layer, item, actor, sign, group."""
    frame = frame[frame.layer.isin(layers)]
    frame = frame.assign(actor=pd.factorize(frame.actor)[0], item=pd.factorize(frame.item)[0])
    frame["group"] = pd.factorize(frame.group)[0]
    return frame[["window", "layer", *KEYS]]


def windows(name):
    """Windows of layers. The tidy frame is cached, since reading the source is the slow part."""
    file = CACHE / f"{name}.parquet"
    if not file.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        DATASETS[name][0]().to_parquet(file, index=False)
        file.chmod(0o600)
    for w, part in pd.read_parquet(file).groupby("window"):
        yield (
            str(w),
            {k: Votes(*(g[c].to_numpy() for c in KEYS)) for k, g in part.groupby("layer")},
        )


def un():
    from scripts.vote_replication import united_nations

    d = united_nations(1980, 2019, whole=True).dropna(subset=["choice"])
    d = d.assign(window=d.year // 5 * 5, layer=d.topic, item=d.event, sign=d.choice, group=d.event)
    return codes(d, sorted(d.layer.unique()))


def ep():
    from scripts.panel_sources import eu_path

    votes = pd.read_csv(eu_path("votes"), low_memory=False)
    subject = pd.read_csv(eu_path("oeil_subject_votes"), dtype={"oeil_subject_code": str})
    subject["layer"] = "oeil" + subject.oeil_subject_code.str.split(".").str[0]
    subject = subject[["vote_id", "layer"]].drop_duplicates()
    subject = subject[~subject.vote_id.duplicated(keep=False)]
    votes = votes[votes.is_main & votes.timestamp.between("2019-07", "2024-06")]
    events = votes.merge(subject, left_on="id", right_on="vote_id")
    # The whole procedure stays in the window of its first vote. Later votes are dropped.
    events["window"] = events.timestamp.str[:4].astype(int)
    group = events.procedure_reference.fillna(events.vote_id.astype(str))
    events = events.assign(group=group)[
        lambda x: x.window == x.groupby("group").window.transform("min")
    ]
    keep = events[["vote_id", "layer", "window", "group"]]
    use = ["vote_id", "member_id", "position"]
    chunks = pd.read_csv(eu_path("member_votes"), usecols=use, chunksize=2_000_000)
    d = pd.concat([c[c.vote_id.isin(keep.vote_id)] for c in chunks])
    d["sign"] = d.position.map({"FOR": 1, "AGAINST": -1})
    d = d.dropna(subset=["sign"]).merge(keep, on="vote_id")
    d = d.rename(columns={"vote_id": "item", "member_id": "actor"})
    return codes(d, sorted(d.layer.unique()))


def birdwatch():
    from scripts.birdwatch_topics import TOPICS, dataset

    d = dataset()
    d["window"] = d.date.dt.month.sub(1) // 2
    d = d[d.window == d.groupby("tweetId").window.transform("min")]
    d = d.rename(columns={"participantId": "actor", "noteId": "item", "vote": "sign"})
    return codes(d.assign(group=d.tweetId), list(TOPICS))


def movielens():
    """Negative control: genres as layers and random fifths of the movies as windows."""
    from scripts.genre_transfer import GENRES, ratings

    d = ratings()
    d["sign"] = np.sign(d.rating - 3)
    movies = np.sort(d.event.unique())
    part = dict(zip(movies, np.random.default_rng(3).integers(0, 5, len(movies)), strict=True))
    d = d[d.sign != 0].assign(window=lambda x: x.event.map(part), layer=lambda x: x.topic)
    return codes(d.assign(item=d.event, group=d.event), list(GENRES))


CHILE = {
    "pensiones": r"pension|\bafps?\b|jubila|previsional",
    "seguridad": r"delincuen|seguridad publica|crimen|narco|carabinero",
    "educacion": r"educaci|universi|escola|profesor|estudiant|gratuidad",
    "salud": r"\bsalud|isapre|fonasa|hospital|pandemia|covid|vacuna",
    "constitucion": r"constituci|constituyente|plebiscito|convencion",
    "economia": r"tributari|impuesto|presupuesto|econom|hacienda|inflacion",
    "trabajo": r"laboral|sindica|salario|sueldo|40 horas|empleo",
    "migracion": r"migra|extranjer|frontera",
}


def chile():
    """Private Chile v5 with provisional layers: keywords in the headline, not validated."""
    raw = DATA_RAW / "red-v5-chile"
    a = pd.read_parquet(raw / "articles_text_v5.parquet", columns=["article_id", "title"])
    text = a.title.fillna("").str.lower().str.normalize("NFKD")
    text = text.str.encode("ascii", "ignore").str.decode("ascii")
    hits = pd.DataFrame({k: text.str.contains(p) for k, p in CHILE.items()})
    a["layer"] = hits.idxmax(axis=1).where(hits.sum(axis=1) == 1)
    use = ["article_id", "period", "from_aid", "to_aid", "from_type", "to_type", "sign"]
    e = pd.read_parquet(raw / "edges.parquet", columns=use)
    e = e[(e.from_type == "roster_actor") & (e.to_type == "roster_actor") & (e.period < "2026")]
    e = e.merge(a[["article_id", "layer"]].dropna(), on="article_id")
    e = e[(e.sign != 0) & (e.from_aid != e.to_aid)]
    e[["i", "j"]] = np.sort(e[["from_aid", "to_aid"]].to_numpy(int), axis=1)
    e["window"] = e.period.str[:4].astype(int) // 2 * 2
    e = np.sign(e.groupby(["window", "layer", "article_id", "i", "j"]).sign.sum())
    e = e[e != 0].reset_index()
    # An edge is an item with two votes, so its product returns the sign of the pair.
    e["item"] = np.arange(len(e))
    ends = [e.assign(actor=e.i, sign=1), e.assign(actor=e.j)]
    return codes(pd.concat(ends).rename(columns={"article_id": "group"}), list(CHILE))


def derstandard(first=0, last=120, width=6):
    """Half-years of comments. Articles opened before a window are left out of its votes."""
    from scripts.derstandard_01c_data import TOPICS, read

    folder = DATA_INTERIM / "derstandard/01c"
    previous = np.zeros(0, int)
    for start in range(first, last, width):
        months = range(start, start + width)
        counts = np.zeros(0, int)
        for m in months:
            c = np.bincount(read(folder, m, "voter"))
            counts = np.pad(counts, (0, max(0, len(c) - len(counts))))
            counts[: len(c)] += c
        # Loose first filter that saves memory. The most active people of this window may enter
        # its panel. Those of the previous one are kept however little they vote now.
        top = np.argsort(-counts, kind="stable")[: 2 * PANEL]
        active = np.zeros(len(counts), bool)
        active[top] = True
        active[previous[previous < len(counts)]] = True
        previous = top
        parts = {k: [] for k in TOPICS}
        base = 0
        for m in months:
            size = np.diff(read(folder, m, "offset"))
            voter, topic = read(folder, m, "voter"), read(folder, m, "topic")
            fresh = (read(folder, m, "first") >= start) & (topic >= 0)
            ok = active[voter] & np.repeat(fresh, size)
            comment = np.repeat(np.arange(len(size), dtype=np.int32), size)[ok]
            sign, article = read(folder, m, "sign")[ok], read(folder, m, "article")
            voter = voter[ok]
            for k, name in enumerate(TOPICS):
                at = topic[comment] == k
                c = comment[at]
                parts[name].append(Votes(c + base, voter[at], sign[at], article[c]))
            base += len(size)
        name = f"{2013 + start // 12}S{start % 12 // 6 + 1}"
        yield name, {k: concat(p) for k, p in parts.items()}


# budget: votes per source layer in the matrix. limit: votes per layer in the model table.
DATASETS = {
    "derstandard": (derstandard, {"budget": 40_000, "limit": 600_000, "centre": True}),
    "un": (un, {"budget": 1_500, "limit": None, "centre": True}),
    "ep": (ep, {"budget": 6_000, "limit": None, "centre": True}),
    "birdwatch": (birdwatch, {"budget": 400, "limit": None, "centre": True, "minimum": 100}),
    "movielens": (movielens, {"budget": 9_000, "limit": None, "centre": True}),
    "chile": (chile, {"budget": 1_000, "limit": None, "centre": False}),
}


# ---------------------------------------------------------------- bench


def frame(now):
    """The most active actors of a window and the pairs that already met in it."""
    actor, count = np.unique(np.concatenate([v.actor for v in now.values()]), return_counts=True)
    panel = np.sort(actor[np.argsort(-count, kind="stable")[:PANEL]])
    met = sum(gram(abs(table(v, panel))) for v in now.values())
    return panel, met[np.triu_indices(len(panel), 1)] > 0


def learn(now, *, limit, centre, rng, known=None):
    """Panel, layer matrices and shared pair scores of one window."""
    panel, seen = known or frame(now)
    upper = np.triu_indices(len(panel), 1)
    inside = {k: v.take(np.isin(v.actor, panel)) for k, v in now.items()}
    inside = {k: replace(v, group=pd.factorize(v.group)[0]) for k, v in inside.items() if len(v)}
    full = {k: sample(v, limit, rng) if limit else v for k, v in inside.items()}
    sims = {k: similarity(table(v, panel), centre) for k, v in full.items()}
    total = sum(sims.values())
    rows = sum(gram(table(v, panel)) for v in full.values())
    rate = rows.sum(axis=0) / np.maximum(np.abs(rows).sum(axis=0), 1e-9)

    def flat(score):
        return scale(score[upper], slice(None)).astype(np.float32)

    shared = {
        "past": flat(total),
        "tendency": flat(rate[:, None] + rate),
        "all": flat(spectral(total)),
        "rank5": flat(spectral(total, 5)),
        "neighbours": flat(neighbours(total)),
    }
    return SimpleNamespace(
        panel=panel, upper=upper, inside=inside, sims=sims, total=total, seen=seen, rate=rate,
        flat=flat, shared=shared,
    )  # fmt: skip


def layer_scores(w, k):
    """Scores of one layer against the rest of the layers, over every panel pair."""
    return {
        "own": w.flat(spectral(w.sims[k])),
        "others": w.flat(spectral(w.total - w.sims[k])),
        "own_past": w.flat(w.sims[k]),
        "own_neighbours": w.flat(neighbours(w.sims[k])),
    }


def targets(w, votes, rng, minimum, cap=CAP):
    """Signs of the pairs of one layer in the next window, or None when a sign is too rare."""
    y = np.sign(gram(table(votes, w.panel))[w.upper]).astype(np.int8)
    at = np.flatnonzero(y)
    if min((y > 0).sum(), (y < 0).sum()) < minimum:
        return None
    if len(at) > cap:
        at = np.sort(rng.choice(at, cap, replace=False))
    return y[at], at, int((y != 0).sum())


def transition(now, after, *, budget, limit, centre, rng, minimum=200, draws=3):
    """Scores learnt in one window and the pair signs of each layer in the next one."""
    w = learn(now, limit=limit, centre=centre, rng=rng)
    inside, panel = w.inside, w.panel
    # Equal vote budgets: one layer alone against the same number of votes from the rest.
    ready = [k for k, v in inside.items() if len(v) >= budget]
    axes = {}

    def axis(names):
        part = concat([sample(inside[j], budget // len(names), rng) for j in names])
        return w.flat(spectral(similarity(table(part, panel), centre)))

    for k in ready:
        axes[k] = [axis([k]) for _ in range(draws)]
        rest = [j for j in ready if j != k]
        if len(rest) >= 2:
            axes["without_" + k] = [axis(rest) for _ in range(draws)]
    cells = {}
    for k, votes in after.items():
        found = targets(w, votes, rng, minimum) if k in w.sims else None
        if not found:
            continue
        y, at, pairs = found
        cells[k] = {
            "y": y,
            "i": w.upper[0][at],
            "j": w.upper[1][at],
            "new": ~w.seen[at],
            "scores": {n: s[at] for n, s in (w.shared | layer_scores(w, k)).items()},
            "axes": {n: np.mean([auc(y, s[at]) for s in v]) for n, v in axes.items()},
            "pairs": pairs,
        }
    return len(panel), cells


def subset(cells, scope):
    """Cells restricted to all pairs, or to pairs without a common item in the training window."""
    out = {}
    for k, c in cells.items():
        m = c["new"] if scope == "new" else np.ones(len(c["y"]), bool)
        if min((c["y"][m] > 0).sum(), (c["y"][m] < 0).sum()) >= 100:
            scores = {n: s[m] for n, s in c["scores"].items()}
            out[k] = {n: c[n][m] for n in ("y", "i", "j")} | {"scores": scores}
    return out


def add_models(cells, before):
    """Fit thresholds and weights on the previous transition, then score this one."""
    y = np.concatenate([c["y"] for c in before.values()])

    def pooled(names):
        return np.concatenate(
            [np.column_stack([c["scores"][n] for n in names]) for c in before.values()]
        )

    cuts = {n: best_cut(y, pooled([n])[:, 0]) for n in SOLO}
    for name, features in LADDER.items():
        x = pooled(features)
        beta = logistic(x, y)
        cuts[name] = best_cut(y, beta[0] + x @ beta[1:])
        for c in cells.values():
            c["scores"][name] = sum(
                (b * c["scores"][n] for b, n in zip(beta[1:], features, strict=True)), beta[0]
            )
    return cuts


def run(name, source=None, seed=6, reps=100, skip=False):
    """Model table, layer matrix and actor bootstrap. skip drops the first, repeated matrix."""
    options = DATASETS[name][1]
    rng = np.random.default_rng(seed)
    models, matrix, boot = [], [], []
    now = before = None
    for window, after in source or windows(name):
        if now:
            n, cells = transition(now, after, rng=rng, **options)
            for target, c in cells.items():
                for layer, value in {} if skip and before is None else c["axes"].items():
                    row = {"window": window, "source": layer, "target": target, "pairs": c["pairs"]}
                    matrix.append(row | {"auc": value})
            for scope in ("all", "new") if before else ():
                test, train = subset(cells, scope), subset(before, scope)
                if not test or not train:
                    continue
                cuts = add_models(test, train)
                noise = rng.exponential(size=(reps, n))
                for target, c in test.items():
                    y, draws = c["y"], {}
                    some = rng.permutation(len(y))[:15_000]
                    w = noise[:, c["i"][some]] * noise[:, c["j"][some]]
                    for model, cut in cuts.items():
                        s = c["scores"][model]
                        row = {"window": window, "target": target, "scope": scope, "model": model}
                        row |= {"pairs": len(y), "conflict_share": (y < 0).mean()}
                        row |= report(*confusion(y, s, cut))
                        row |= {"auc": auc(y, s), "ap_conflict": average_precision(y, s)}
                        models.append(row)
                        draws[model] = auc(y[some], s[some], w)
                    boot.append((scope, draws))
            before = cells or before
        now = after
    return pd.DataFrame(models), pd.DataFrame(matrix), boot


def spread(boot):
    """Mean over cells of the AUC with actor weights, and its gain over two references."""
    rows = []
    for scope in ("all", "new"):
        draws = [d for s, d in boot if s == scope]
        mean = {m: np.mean([d[m] for d in draws], axis=0) for m in (draws[0] if draws else ())}
        step = dict(zip(list(LADDER)[1:], LADDER, strict=False))
        for m, v in mean.items():
            row = {"scope": scope, "model": m}
            pairs = {"auc": v, "gain": v - mean["logit_base"]}
            if m in step:
                pairs["step"] = v - mean[step[m]]
            for key, x in pairs.items():
                row[key + "_low"], row[key + "_high"] = np.quantile(x, [0.025, 0.975])
            rows.append(row)
    return pd.DataFrame(rows)


def summarise(models, bounds):
    """Every layer and window counts the same."""
    keys = ["scope", "model"]
    values = models.select_dtypes("number").columns.drop("pairs")
    out = models.groupby(keys, sort=False)[values].mean().reset_index()
    cells = models.groupby(keys).size().rename("cells").reset_index()
    out = out.merge(cells, on=keys).merge(bounds, on=keys)
    out["lift_conflict"] = out.ap_conflict / out.conflict_share
    return out


def chunk(first):
    """Six half-years of DerStandard with the two windows that its first forecast needs."""
    start = max(0, first - 12)
    return run("derstandard", derstandard(start, first + 36), seed=first, skip=start > 0)


def bench(name):
    if name != "derstandard":
        return run(name)
    with ProcessPoolExecutor(WORKERS) as pool:
        models, matrix, boot = zip(*pool.map(chunk, range(12, 120, 36)), strict=True)
    return pd.concat(models), pd.concat(matrix), list(chain(*boot))


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names or DATASETS:
        began = time.time()
        models, matrix, boot = bench(name)
        matrix.to_csv(OUT / f"{name}-matrix.csv", index=False, float_format="%.4f")
        if len(models):
            models.to_csv(OUT / f"{name}-cells.csv", index=False, float_format="%.4f")
            table = summarise(models, spread(boot))
            table.to_csv(OUT / f"{name}-models.csv", index=False, float_format="%.4f")
        print(f"{name}: {len(models)} rows, {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
