"""Choose, before the test semester, the subjects whose forecasts reach 70 % precision for
both signs. Plan in docs/research/derstandard-selection.md.

Uses the published table of scripts.derstandard_subjects for 2013-2021 and computes the two
windows tested in 2022. Only aggregates are written to docs/.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import shared
from scripts.derstandard_subjects import VOTES, WINDOWS, eligible, label, window
from scripts.derstandard_war import matched, scores
from scripts.derstandard_war_axis import precision
from scripts.un_transfer import side

TARGET, MIN_PAIRS, MIN_HISTORY = 0.70, 100, 50
SIGNS = ("agree", "conflict")


def camps(votes, n, rng):
    return side(scores(matched(votes, min(VOTES, len(votes)), rng), n))


def rehearse(train, subject, n, rng):
    """Learn on the first two thirds of a subject's votes and score the remaining articles."""
    own = train[train.subject == subject]
    order = own.groupby("article").agg(published=("published", "first"), votes=("sign", "size"))
    order = order.sort_values(["published", "article"])
    cut = order.published[order.votes.cumsum() > 2 / 3 * len(own)].iloc[0]
    past, late = own[own.published < cut], own[own.published >= cut]
    old = shared(train[train.published < cut], n)
    sides = {"own": camps(past, n, rng)}
    with np.errstate(invalid="ignore", divide="ignore"):
        return next(r for r in precision(late, sides, old, rng, 1) if r["scope"] == "new")


def cached(job):
    """Aggregates of one window, kept in results/ so an interrupted run can resume."""
    path = ROOT / "results" / "derstandard-selection" / f"{label(job[1])}.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_text(json.dumps(evaluate(job), default=float))
        part.rename(path)
    return json.loads(path.read_text())


def evaluate(job):
    data, k = job
    train, test = window(data, k)
    n = int(max(train.voter.max(), test.voter.max())) + 1
    names = eligible(train, test)
    inner, final = [], []
    for s in names:
        rng = np.random.default_rng([111, k, *s.encode()])
        inner.append({"window": label(k), "subject": s, **rehearse(train, s, n, rng)})
    if k >= WINDOWS:
        old = shared(train, n)
        for s in names:
            rng = np.random.default_rng([112, k, *s.encode()])
            own = train.subject == s
            sides = {"own": camps(train[own], n, rng), "general": camps(train[~own], n, rng)}
            rows = precision(test[test.subject == s], sides, old, rng, 200)
            final += [{"window": label(k), "subject": s, **r} for r in rows if r["scope"] == "new"]
    return inner, final


def wide(signs):
    """One row per case, with hits and forecasts of each sign for own and general camps."""
    out = signs[signs.camps == "own"].set_index(["window", "subject"])
    out = out[["pairs", "conflict_chance", "agree_precision", "conflict_precision"]].copy()
    for name, part in signs.groupby("camps"):
        part = part.set_index(["window", "subject"])
        for sign in SIGNS:
            hits = part[sign + "_recall"] * part[sign + "_chance"] * part.pairs
            out[f"{name}_{sign}_hits"] = hits
            out[f"{name}_{sign}_said"] = hits / part[sign + "_precision"]
    return out.reset_index()


def calibrated(cases):
    """Forecast final precision from the rehearsal, learning only from earlier windows."""
    order = cases.window.rank(method="dense")
    out = pd.Series(False, index=cases.index)
    usable = cases.inner_agree.notna() & cases.inner_conflict.notna()
    for k in np.unique(order):
        past, now = usable & (order < k), usable & (order == k)
        if past.sum() < MIN_HISTORY or not now.any():
            continue
        good = np.ones(now.sum(), bool)
        for sign in SIGNS:
            x = cases[["inner_" + sign, "inner_chance"]].assign(one=1.0).to_numpy()
            beta = np.linalg.lstsq(x[past], cases[sign + "_precision"][past], rcond=None)[0]
            good &= x[now] @ beta >= TARGET
        out[now] = good
    return out


def choose(cases):
    enough = cases.inner_pairs >= MIN_PAIRS
    direct = enough & (cases.inner_agree >= TARGET) & (cases.inner_conflict >= TARGET)
    return cases.assign(direct=direct, calibrated=calibrated(cases))


def pooled(cases, rng, reps=2000):
    """Joint precision of the chosen cases, with intervals over whole subjects."""
    good = (cases.agree_precision >= TARGET) & (cases.conflict_precision >= TARGET)
    out = {"cases": len(cases), "subjects": cases.subject.nunique(), "good": int(good.sum())}
    out["pairs"] = cases.pairs.sum()
    if not len(cases):
        return out
    share = (cases.conflict_chance * cases.pairs).sum() / cases.pairs.sum()
    out["agree_chance"], out["conflict_chance"] = 1 - share, share
    columns = [f"{c}_{s}_{x}" for c in ("own", "general") for s in SIGNS for x in ("hits", "said")]
    total = cases.groupby("subject")[columns].sum()
    take = rng.integers(len(total), size=(reps, len(total)))
    boot = total.to_numpy()[take].sum(axis=1)
    value = total.sum().to_numpy()
    for i in range(0, len(columns), 2):
        name = columns[i][: -len("_hits")]
        out[name] = value[i] / value[i + 1]
        low, high = np.percentile(boot[:, i] / boot[:, i + 1], [2.5, 97.5])
        out[name + "_low"], out[name + "_high"] = low, high
    return out


def verdict(row):
    ok = row["cases"] >= 5 and row["subjects"] >= 3
    ok = ok and min(row["own_agree"], row["own_conflict"]) >= TARGET
    solid = ok and min(row["own_agree_low"], row["own_conflict_low"]) > TARGET
    return "solid" if solid else "achieved" if ok else "not achieved"


def main(data, workers):
    inner, final = [], []
    # The two windows with a full evaluation go first because they take longer.
    jobs = [WINDOWS + 1, WINDOWS, *range(WINDOWS)]
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
        running = {pool.submit(cached, (data, k)): k for k in jobs}
        for job in as_completed(running):
            a, b = job.result()
            inner += a
            final += b
            print(label(running[job]), len(a), flush=True)
    docs = ROOT / "docs" / "research"
    published = pd.read_csv(docs / "derstandard-subjects-precision.csv")
    inner = pd.DataFrame(inner).rename(
        columns={
            "pairs": "inner_pairs",
            "agree_precision": "inner_agree",
            "conflict_precision": "inner_conflict",
            "conflict_chance": "inner_chance",
        }
    )[["window", "subject", "inner_pairs", "inner_agree", "inner_conflict", "inner_chance"]]
    cases = wide(pd.concat([published, pd.DataFrame(final)], ignore_index=True))
    cases = cases.merge(inner, on=["window", "subject"], how="left", validate="one_to_one")
    cases = choose(cases.sort_values(["window", "subject"], ignore_index=True))
    late = cases.window.isin([label(WINDOWS), label(WINDOWS + 1)])
    rows = []
    for period, part in (("2013-2021", cases[~late]), ("2022", cases[late])):
        rules = {"all": part.window.notna(), "direct": part.direct, "calibrated": part.calibrated}
        for rule, keep in rules.items():
            row = pooled(part[keep], np.random.default_rng(113))
            rows.append({"period": period, "rule": rule, **row})
            if period != "2022" and rule != "all" and keep.any():
                rows[-1]["reading"] = verdict(row)
    summary = pd.DataFrame(rows)
    for name, frame in (("", cases), ("-summary", summary)):
        frame.to_csv(docs / f"derstandard-selection{name}.csv", index=False, float_format="%.6f")
    print(summary.T.to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/interim/derstandard"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    main(args.data, args.workers)
