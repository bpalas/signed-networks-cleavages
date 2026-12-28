"""Coverage and outcome sensitivity of the fixed-panel transfer experiment."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.topic_panel import fixed_panels
from scripts.topic_transfer import OUT, YEARS, eligible_pairs, load_topics

DATA = Path("../signed-cleavage-chile/data/mart/signed_network.parquet")
KEYS = ["year", "macro_topic", "actor_1", "actor_2"]


def audit(d):
    if d.isna().any().any() or d.duplicated(KEYS[1:] + ["semester"]).any():
        raise ValueError("Missing values or duplicate pair-topic-semester keys")
    if (
        (d.actor_1 >= d.actor_2).any()
        or (d[["n_pos", "n_neg"]] < 0).any().any()
        or ((d.n_pos + d.n_neg) <= 0).any()
    ):
        raise ValueError("Invalid endpoints or counts")
    d = d.copy()
    d["year"] = 2014 + (d.semester.str[:4].astype(int) - 2014) // 4 * 4
    d = d[d.year.isin(YEARS)]
    g = (
        d.groupby(KEYS)
        .agg(pos=("n_pos", "sum"), neg=("n_neg", "sum"), semesters=("semester", "size"))
        .reset_index()
    )
    g["n"] = g.pos + g.neg
    g["mixed"] = (g.pos > 0) & (g.neg > 0)
    g["tie"] = g.pos == g.neg
    rows = []
    for year, t in g.groupby("year"):
        typed = t[~t.macro_topic.isin(["otro", "no_politico"])]
        rows.append(
            {
                "year": year,
                "interactions": t.n.sum(),
                "other": t.loc[t.macro_topic == "otro", "n"].sum(),
                "labeled": typed.n.sum(),
                "pairs_by_topic": len(typed),
                "single": (typed.n == 1).sum(),
                "mixed": typed.mixed.sum(),
                "ties": typed.tie.sum(),
            }
        )
    return pd.DataFrame(rows), g.rename(columns={"actor_1": "i", "actor_2": "j"})


def score(test):
    npos = int((test.sign == 1).sum())
    nneg = int((test.sign == -1).sum())
    value = test.groupby("sign").correct.mean().mean() if min(npos, nneg) else np.nan
    return {
        "pairs": len(test),
        "positive": npos,
        "negative": nneg,
        "accuracy": value,
        "eligible": min(npos, nneg) >= 10,
    }


def sensitivity(g, edges, panels, topics, reference):
    fixed = fixed_panels(panels, topics)
    support = {(y, t): v for (y, t), v in g.groupby(["year", "macro_topic"])}
    rows = []
    for r in reference.itertuples():
        key = (r.year, r.source)
        target = (r.year, r.target)
        p = fixed[key]
        t, _, _ = eligible_pairs(edges[key], edges[target], p)
        t = t.merge(
            support[target][["i", "j", "n", "mixed", "semesters"]],
            on=["i", "j"],
            how="left",
            validate="1:1",
        )
        assert t.n.notna().all()
        t["correct"] = t.i.map(p.z) * t.j.map(p.z) == t.sign
        assert np.isclose(score(t)["accuracy"], r.accuracy) and len(t) == r.positive + r.negative
        for name, sub in [
            ("all", t),
            ("unanimous", t[~t.mixed]),
            ("single", t[t.n == 1]),
            ("repeated", t[t.n >= 2]),
            ("multisemester", t[t.semesters >= 2]),
        ]:
            rows.append(
                {
                    "year": r.year,
                    "source": r.source,
                    "target": r.target,
                    "filter": name,
                    **score(sub),
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    coverage, g = audit(pd.read_parquet(DATA))
    edges, panels, _, topics = load_topics()
    detail = sensitivity(g, edges, panels, topics, pd.read_csv(OUT / "04-directions.csv"))
    summary = (
        detail.groupby(["year", "filter"])
        .agg(
            pairs=("pairs", "sum"),
            eligible=("eligible", "sum"),
            scored=("accuracy", "count"),
            accuracy=("accuracy", "mean"),
        )
        .reset_index()
    )
    summary.loc[summary.scored != 4, "accuracy"] = np.nan
    for name, frame in [("coverage", coverage), ("detail", detail), ("summary", summary)]:
        if name != "detail":
            print(frame.to_string(index=False))
        frame.to_csv(OUT / f"04-quality-{name}.csv", index=False, float_format="%.8f")
