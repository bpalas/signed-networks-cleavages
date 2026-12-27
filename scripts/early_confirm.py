"""Confirmation of early_votes on the votes of the European Parliament since July 2024.

`rehearse` runs the whole procedure on the previous term, already explored. `confirm` opens the
reserved term. It refuses to run if the protocol changed after it was sealed, and only runs once.

    .venv/bin/python -m scripts.early_confirm rehearse
    .venv/bin/python -m scripts.early_confirm seal
    .venv/bin/python -m scripts.early_confirm confirm
"""

import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT
from sklearn.feature_extraction.text import TfidfVectorizer

from scripts import early_votes as early
from scripts.layer_bench import auc
from scripts.panel_sources import eu_path
from scripts.text_axis import MINORITY, NEAR, RANK, folder, pair_auc

OUT = ROOT / "docs/research/experiments/08-early-votes"
PROTOCOL = OUT / "protocol.md"
SEAL = OUT / "protocol-seal.json"
TERMS = {"rehearse": ("2019-07", "2024-06"), "confirm": ("2024-07", "2027")}
MONTHS = 24  # votes that feed the axes, always from the same term
LEAST = 60  # contested items needed before the first forecast
STEPS = (0, 5, 10, 20)
DIVIDED = 0.2


def load(low, high):
    """Same rules as the exploration: main votes, one topic, the first vote of each procedure."""
    a = pd.read_csv(eu_path("votes"), low_memory=False)
    b = pd.read_csv(eu_path("oeil_subject_votes"), dtype={"oeil_subject_code": str})
    b["topic"] = b.oeil_subject_code.str.split(".").str[0]
    b = b[["vote_id", "topic"]].drop_duplicates()
    b = b[~b.vote_id.duplicated(keep=False)]
    a = a[a.timestamp.between(low, high) & a.is_main]
    a = a[a.procedure_reference.notna() & a.procedure_title.notna()]
    a = a.merge(b, left_on="id", right_on="vote_id").sort_values(["timestamp", "id"])
    a = a.drop_duplicates("procedure_reference")
    a = a[a.procedure_title.str.len() > 5].set_index("vote_id")
    use = ["vote_id", "member_id", "position"]
    chunks = pd.read_csv(eu_path("member_votes"), usecols=use, chunksize=1_000_000)
    v = pd.concat([c[c.vote_id.isin(a.index)] for c in chunks])
    v["sign"] = v.position.map({"FOR": 1, "AGAINST": -1})
    v = v.dropna(subset=["sign"]).pivot(index="vote_id", columns="member_id", values="sign")
    v = v.reindex(a.index).dropna(how="all").fillna(0).astype(np.float32)
    up, down = (v > 0).sum(axis=1), (v < 0).sum(axis=1)
    minority = np.minimum(up, down) / (up + down)
    v = v[minority >= MINORITY]
    items = a.loc[v.index, ["timestamp", "procedure_title", "topic"]]
    items.columns = ["date", "text", "topic"]
    month = items.date.str[:4].astype(int) * 12 + items.date.str[5:7].astype(int) - 1
    return items.assign(month=month, minority=minority[v.index]), v


def month_rows(job):
    items, votes, member, month = job
    old = np.flatnonzero(items.month.between(month - MONTHS, month - 1))
    new = np.flatnonzero(items.month == month)
    m = pd.read_csv(eu_path("group_memberships"))
    m = m[m.start_date < f"{month // 12}-{month % 12 + 1:02d}-01"].sort_values("start_date")
    m = m.drop_duplicates("member_id", keep="last").set_index("member_id")
    panel = (votes[old] != 0).mean(axis=0) >= 0.3
    group = pd.Series(member[panel]).map(m.group_code).fillna("unknown")
    votes = votes[:, panel]
    words = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(items.text.iloc[old])
    words = words.transform(items.text)
    near = (words[new] @ words[old].T).max(axis=1).toarray().ravel()
    past = votes[old]
    there = past != 0
    mean = past.sum(axis=1, keepdims=True) / there.sum(axis=1, keepdims=True)
    z = np.where(there, past - mean, 0)
    unit = z / np.linalg.norm(z, axis=1, keepdims=True)
    one = np.eye(group.nunique())[pd.factorize(group)[0]]
    bases = {
        "axes": np.linalg.svd(unit, full_matrices=False)[2][:RANK].T,
        "group": one / np.linalg.norm(one, axis=0),
    }
    models = {}
    for name, b in bases.items():
        p = z @ b
        noise = ((z - p @ b.T)[there] ** 2).mean()
        models[name] = b, early.positive(p.T @ p / len(p)), noise
    axis = bases["axes"][:, 0]
    rng = np.random.default_rng([11, month])
    rows = []
    for t in new[near < NEAR]:
        v = votes[t]
        base = {"item": items.index[t], "block": f"{month // 6}-{items.topic.iloc[t]}"}
        base |= {"minority": items.minority.iloc[t], "actors": int((v != 0).sum())}
        for draw in range(early.DRAWS):
            order = rng.permutation(np.flatnonzero(v))
            seen, held = order[: len(order) // 2], order[len(order) // 2 :][: early.EVALUATED]
            if min((v[held] > 0).sum(), (v[held] < 0).sum()) < 3:
                continue
            y, main = v[held] - v[held].mean(), axis[held] - axis[held].mean()
            share = (y @ main) ** 2 / (y @ y) / (main @ main)
            b, m, noise = models["axes"]
            best = seen[early.informative(b[seen], m, noise, max(STEPS))]
            for how, pick in (("random", seen), ("chosen", best)):
                for k in STEPS:
                    row = base | {"draw": draw, "how": how, "votes": k, "share": share}
                    # In the rehearsal the items that cut across the axis were the less unanimous.
                    row["cross_unanimity"] = -abs(v[pick[:k]].mean()) if k else 0.0
                    for name, (b, m, noise) in models.items():
                        some = pick[:k]
                        mu, cov = early.posterior(b[some], v[some], m, noise) if k else (0, m)
                        w = np.outer(mu, mu) + cov if k else m
                        row[f"pairs_{name}"] = pair_auc(v[held], b[held] @ w @ b[held].T)
                        side = axis @ b
                        row[f"cross_{name}"] = -(side @ w @ side) / np.trace(w)
                    rows.append(row)
    return rows


def crossing(g, name, weight):
    """AUC to find the items that cut across the main axis, averaged over the draws."""
    out = []
    for _, d in g.groupby("draw"):
        low = np.where(d.share < early.CROSS, 1, -1)
        w = weight[:, d.code.to_numpy()]
        out.append(np.r_[auc(low, d[name].to_numpy()), auc(low, d[name].to_numpy(), w)])
    return np.mean(out, axis=0)


def line(contrast, g, x):
    low, high = np.nanquantile(x[1:], [0.025, 0.975])
    cases = {"items": g["item"].nunique(), "crossing": (g.share < early.CROSS).mean()}
    return {"contrast": contrast} | cases | {"value": x[0], "low": low, "high": high}


def tests(d, reps=2000):
    d = d.assign(code=pd.factorize(d.block)[0])
    n = d.code.max() + 1
    weight = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), reps).astype(float)
    ten = d[d.votes == 10]
    shuffled, chosen = ten[ten.how == "random"], ten[ten.how == "chosen"]
    rows = []
    for label, least in (("", 0), (", divided items", DIVIDED)):
        g, c = shuffled[shuffled.minority >= least], chosen[chosen.minority >= least]
        found = {k: crossing(g, f"cross_{k}", weight) for k in ("axes", "unanimity", "group")}
        rows += [line(f"crossing, {k}{label}", g, x) for k, x in found.items()]
        for rival in ("unanimity", "group"):
            gap = found["axes"] - found[rival]
            rows.append(line(f"crossing, axes minus {rival}{label}", g, gap))
        best = crossing(c, "cross_axes", weight)
        rows.append(line(f"crossing, chosen votes{label}", c, best))
        rows.append(line(f"crossing, chosen minus random{label}", c, best - found["axes"]))
        by = g.assign(gain=g.pairs_axes - g.pairs_group).groupby("code").gain.agg(["sum", "size"])
        by = by.reindex(range(n), fill_value=0).to_numpy()
        draws = (weight @ by[:, 0]) / (weight @ by[:, 1])
        gain = np.r_[by[:, 0].sum() / by[:, 1].sum(), draws]
        rows.append(line(f"pairs, axes minus group{label}", g, gain))
    return pd.DataFrame(rows)


def curve(d):
    d = d.assign(code=0)
    rows = [
        {"how": how, "votes": k, "pairs_axes": g.pairs_axes.mean()}
        | {"pairs_group": g.pairs_group.mean()}
        | {f"cross_{m}": crossing(g, f"cross_{m}", np.ones((1, 1)))[0] for m in ("axes", "group")}
        for (how, k), g in d.groupby(["how", "votes"])
    ]
    return pd.DataFrame(rows)


def digest():
    code = [ROOT / "scripts" / f"{n}.py" for n in ("early_confirm", "early_votes", "text_axis")]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [PROTOCOL, *code]}


def seal():
    stamp = {"sealed": datetime.now(UTC).isoformat(timespec="seconds"), "sha256": digest()}
    SEAL.write_text(json.dumps(stamp, indent=2) + "\n")
    print(SEAL.read_text())


def main(name):
    began = time.time()
    table = OUT / f"{name}-tests.csv"
    if name == "confirm":
        if json.loads(SEAL.read_text())["sha256"] != digest():
            raise SystemExit("The protocol or the code changed after the seal.")
        if table.exists():
            raise SystemExit("The reserve was already opened.")
    items, votes = load(*TERMS[name])
    items.to_parquet(folder() / f"{name}-items.parquet")
    past = items.groupby("month").size().sort_index()
    ready = [
        m for m in past.index if past[(past.index >= m - MONTHS) & (past.index < m)].sum() >= LEAST
    ]
    jobs = [(items, votes.to_numpy(), votes.columns.to_numpy(), m) for m in ready]
    with ProcessPoolExecutor(5) as pool:
        d = pd.DataFrame([r for p in pool.map(month_rows, jobs) for r in p])
    d.to_parquet(folder() / f"{name}-rows.parquet")
    result = tests(d)
    result.to_csv(table, index=False, float_format="%.4f")
    curve(d).to_csv(OUT / f"{name}-curve.csv", index=False, float_format="%.4f")
    first = f"{min(ready) // 12}-{min(ready) % 12 + 1:02d}"
    print(f"{name}: {len(items)} contested, first forecast {first}, {time.time() - began:.0f} s")
    print(result.round(3).to_string(index=False))
    print(curve(d).round(3).to_string(index=False))


if __name__ == "__main__":
    seal() if sys.argv[1] == "seal" else main(sys.argv[1])
