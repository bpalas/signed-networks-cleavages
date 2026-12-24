"""Reproduce DF4 profiles from public panels and optionally private Chile v5."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.annotations import write_groups, write_topics
from signed_roles.builders.public import read_snap_bitcoin
from signed_roles.df4 import STATISTICS, tested_units
from signed_roles.network import SignedNetwork
from signed_roles.rust_df4 import run_df4
from signed_roles.sources import fetch

from scripts import chile_v5, genre_transfer, un_transfer

VARIANTS = {
    "alpha": ("alpha", "alpha-negative"),
    "otc": ("otc", "otc-negative"),
    "un": ("un-raw", "un-centered"),
    "movies": ("movies-raw", "movies-centered"),
    "senate": ("senate-raw", "senate-centered"),
    "chile": ("chile", "verbatim"),
}


def partial_conjunction(p):
    """Bonferroni test for a strict majority of eligible units under dependence."""
    p = np.sort(np.asarray(p, dtype=float))
    if not len(p) or not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
        raise ValueError("Expected valid raw p values")
    k = len(p) // 2 + 1
    return min(1.0, (len(p) - k + 1) * p[k - 1])


def summarize(rows, network):
    expected = VARIANTS[network]
    output = []
    for clause, group in rows.groupby("clause"):
        ps = group.pivot(index="unit", columns=["network_id", "statistic"], values="p")
        required = pd.MultiIndex.from_product([expected, STATISTICS[clause]])
        if set(ps.columns) != set(required) or ps.isna().any().any():
            raise ValueError(f"Incomplete paired profile: {network} {clause}")
        unit = ps.max(axis=1)
        effects = group.groupby(["statistic", "unit"]).excess.min().groupby(level=0).median()
        output.append(
            {
                "network": network,
                "clause": clause,
                "units": len(unit),
                "required": len(unit) // 2 + 1,
                "p_majority": partial_conjunction(unit),
                **{f"delta_{k}": v for k, v in effects.items()},
            }
        )
    result = pd.DataFrame(output)
    result["holm_network"] = un_transfer.holm(result.p_majority.to_numpy())
    return result


def export(folder, networks):
    profiles = []
    summary = []
    for name in networks:
        rows = pd.concat(
            [pd.read_csv(folder / (v + ".csv"), dtype={"unit": str}) for v in VARIANTS[name]]
        )
        profiles.append(rows)
        summary.append(summarize(rows, name))
    pd.concat(profiles).to_csv(folder / "profile-units.csv", index=False, float_format="%.7g")
    pd.concat(summary).to_csv(folder / "profile-clauses.csv", index=False, float_format="%.7g")


def profile(raw):
    rows = tested_units(raw)
    rows["excess"] = rows.obs - rows.null_mean
    rows["z"] = rows.excess / rows.null_sd.where(rows.null_sd > 0)
    return rows


def save(folder, name, layers):
    ids = np.union1d(layers.u, layers.v)
    layers = layers.copy()
    layers["u"], layers["v"] = np.sort(
        np.searchsorted(ids, layers[["u", "v"]].to_numpy()), axis=1
    ).T
    layers = layers[layers.u != layers.v].copy()
    keys = ["u", "v", "t"]
    total = layers.groupby(keys).value.sum().reset_index()

    def signed(df):
        df = df[abs(df.value) > 1e-10]
        return df.assign(sign=np.sign(df.value), weight=abs(df.value))

    net = SignedNetwork.from_edges(
        signed(total),
        list(map(str, range(len(ids)))),
        {
            "network_id": name,
            "domain": "df4-profile",
            "source": name,
            "builder": "scripts/df4_profile.py",
        },
    )
    path = net.write(folder)
    if "topic" in layers:
        write_topics(path, signed(layers))
    return path


def projected(panels, center):
    rows = []
    for (t, k), x in panels.items():
        x = x[:, np.isfinite(x).any(axis=0)]
        if center:
            x = x - np.nanmean(x, axis=0)
        x = np.nan_to_num(x)
        i, j = np.triu_indices(len(x), 1)
        rows.append(pd.DataFrame({"u": i, "v": j, "value": (x @ x.T)[i, j], "topic": k, "t": t}))
    return pd.concat(rows, ignore_index=True)


def senate():
    members, votes = [], []
    for t in (115, 116, 117):

        def read(kind, t=t):
            name = f"S{t}_{kind}.csv"
            return pd.read_csv(
                fetch(
                    f"https://voteview.com/static/data/out/{kind}/{name}",
                    "voteview",
                    name,
                    "Voteview research",
                )
            )

        m = read("members").query("chamber=='Senate'")
        members.append(m[["congress", "icpsr", "party_code"]])
        calls = read("rollcalls").dropna(subset=["bill_number"])
        calls["topic"] = np.where(calls.bill_number.str.startswith("PN"), "nominations", "other")
        d = read("votes").merge(calls[["rollnumber", "topic"]], on="rollnumber", validate="m:1")
        d = d[d.icpsr.isin(m.icpsr)].copy()
        d["choice"] = d.cast_code.map({1: 1, 6: -1})
        votes.append(d)
    ids = np.sort(pd.concat(members).icpsr.unique())
    groups = pd.concat(members).rename(columns={"congress": "t", "party_code": "group"})
    groups["node"] = np.searchsorted(ids, groups.icpsr)
    panels = {
        k: d.pivot(index="icpsr", columns="rollnumber", values="choice")
        .reindex(ids)
        .to_numpy(float)
        for k, d in pd.concat(votes).groupby(["congress", "topic"])
    }
    return panels, groups


def response_panels(dataset):
    if dataset == "senate":
        panels, _ = senate()
    elif dataset == "un":
        data = un_transfer.blocks(un_transfer.united_nations(1995, 2019, whole=True))
        ids = sorted(set().union(*(x.index for x in data.values())))
        panels = {k: x.reindex(ids).to_numpy(float) for k, x in data.items()}
    else:
        tables = genre_transfer.tables(genre_transfer.ratings(), genre_transfer.GENRES, 15)
        panels = {(0, k): x for k, x in tables.items()}
    return panels


def inputs(dataset):
    if dataset in ("alpha", "otc"):
        f = f"soc-sign-bitcoin{dataset}.csv.gz"
        path = fetch(
            "https://snap.stanford.edu/data/" + f, "bitcoin", f, "SNAP Bitcoin trust research"
        )
        d = read_snap_bitcoin(path)
        d = d[d.year.between(2011, 2014)].copy()
        d["value"] = np.sign(d.value)
        d = d.rename(columns={"src": "u", "dst": "v", "year": "t"})
        yield dataset, d
        d[["u", "v"]] = np.sort(d[["u", "v"]].to_numpy(), axis=1)
        yield dataset + "-negative", d.groupby(["u", "v", "t"], as_index=False).value.min()
    elif dataset == "chile":
        raw = chile_v5.load()
        for name, d in [("chile", raw), ("verbatim", raw[raw.quote_verbatim])]:
            yield (
                name,
                chile_v5.aggregate(d).rename(
                    columns={"i": "u", "j": "v", "year": "t", "sign": "value", "layer": "topic"}
                ),
            )
    else:
        panels = response_panels(dataset)
        for center in [True, False]:
            yield dataset + ("-centered" if center else "-raw"), projected(panels, center)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset",
        choices=["alpha", "otc", "un", "movies", "chile", "senate", "summary", "public-summary"],
    )
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.dataset in ("summary", "public-summary"):
        export(args.out, [n for n in VARIANTS if n != "chile" or args.dataset == "summary"])
        raise SystemExit
    for name, frame in inputs(args.dataset):
        path = save(args.out / "inputs", name, frame)
        if args.dataset == "senate":
            write_groups(path, senate()[1])
        rows = run_df4([path], args.out / name, reps=199, perm_reps=999, threads=2)
        profile(rows).to_csv(args.out / (name + ".csv"), index=False, float_format="%.7g")
        print(name, flush=True)
