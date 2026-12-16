"""Non-political sources added to test where cleavages exist: an online game
with wars and alliances, yeast genetic interactions, brain functional
connectivity and sea-surface temperature teleconnections."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from signed_roles.network import SignedNetwork

# Costanzo et al. 2016 stringent cutoffs on epsilon [verificar]; the matrix
# release carries no p-values, so the magnitude cutoff is the only filter.
EPSILON_NEGATIVE = -0.12
EPSILON_POSITIVE = 0.16


def index_edges(pairs: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    labels = sorted(set(pairs["a"]) | set(pairs["b"]))
    position = {label: i for i, label in enumerate(labels)}
    edges = pd.DataFrame({"u": pairs["a"].map(position), "v": pairs["b"].map(position),
                          "sign": pairs["sign"], "weight": pairs["weight"], "t": pairs["t"]})
    return edges, labels


def unordered(frame: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    frame = frame[frame[a] != frame[b]].copy()
    lo = np.where(frame[a] < frame[b], frame[a], frame[b])
    hi = np.where(frame[a] < frame[b], frame[b], frame[a])
    frame["a"], frame["b"] = lo, hi
    return frame


TRAVIAN_DAYS = 30
TRAVIAN_LAYERS = (("attack", "Attacks-Network-CSV", -1), ("message", "Messages-Network-CSV", 1),
                  ("trade", "Trades-Network-CSV", 1))


def read_travian(root: Path) -> pd.DataFrame:
    """Daily interactions per unordered pair: attacks are hostile, messages and
    trades cooperative."""
    frames = []
    for kind, folder, sign in TRAVIAN_LAYERS:
        for path in sorted((root / folder).glob("*.csv")):
            day = int(re.search(r"-(\d+)\.csv$", path.name).group(1))
            frame = pd.read_csv(path, header=None, names=["time", "src", "dst"])
            frame["day"], frame["value"], frame["kind"] = day, sign, kind
            frames.append(frame[["src", "dst", "day", "value", "kind"]])
    return unordered(pd.concat(frames, ignore_index=True), "src", "dst")


def travian_period(day: pd.Series | int, period_days: int | None):
    """Weekly windows with the last one absorbing days 22 to 30."""
    if period_days is None:
        return day * 0
    return ((day - 1) // period_days).clip(upper=3) if isinstance(day, pd.Series) else min((day - 1) // period_days, 3)


def travian_network(root: Path, period_days: int | None, network_id: str) -> SignedNetwork:
    events = read_travian(root)
    events["t"] = travian_period(events["day"], period_days)
    net = events.groupby(["a", "b", "t"])["value"].agg(["sum", "size"]).reset_index()
    net = net[net["sum"] != 0]
    net["sign"] = np.sign(net["sum"]).astype(np.int8)
    net["weight"] = net["size"].astype(float)
    net["a"], net["b"] = net["a"].astype(str), net["b"].astype(str)
    edges, labels = index_edges(net)
    meta = {"network_id": network_id, "domain": "games", "source": "https://ial.eecs.ucf.edu/travian.php",
            "builder": "signed_roles.builders.extra.travian_network",
            "sign": "sign of (messages + trades - attacks) per pair",
            "period": "whole 30 days" if period_days is None else f"{period_days}-day windows (last absorbs the rest)"}
    return SignedNetwork.from_edges(edges, labels, meta)


def read_cdt(zf: zipfile.ZipFile, name: str) -> pd.DataFrame:
    """Clustered matrix of epsilon scores: rows are query strains, columns array
    strains; returned long by gene (ORF), averaging alleles of the same gene."""
    text = zf.read(name).decode("latin-1")
    lines = text.splitlines()
    header = lines[0].split("\t")
    array_orf = lines[2].split("\t")
    body = pd.read_csv(io.StringIO("\n".join(lines[3:])), sep="\t", header=None, names=header, low_memory=False)
    values = body.iloc[:, 6:].apply(pd.to_numeric, errors="coerce").to_numpy()
    query_orf = body["ORF"].astype(str).to_numpy()
    cols = np.array(array_orf[6:])
    i, j = np.nonzero(~np.isnan(values))
    long = pd.DataFrame({"q": query_orf[i], "r": cols[j], "eps": values[i, j]})
    long = unordered(long, "q", "r")
    return long.groupby(["a", "b"], as_index=False)["eps"].mean()


def costanzo_network(zip_path: Path, screens: tuple[str, ...], network_id: str) -> SignedNetwork:
    with zipfile.ZipFile(zip_path) as zf:
        names = {re.search(r"SGA_(\w+)_clustered\.cdt$", n).group(1): n for n in zf.namelist()
                 if n.endswith("_clustered.cdt")}
        long = pd.concat([read_cdt(zf, names[s]) for s in screens], ignore_index=True)
    long = long.groupby(["a", "b"], as_index=False)["eps"].mean()
    long = long[(long["eps"] <= EPSILON_NEGATIVE) | (long["eps"] >= EPSILON_POSITIVE)]
    long["sign"] = np.sign(long["eps"]).astype(np.int8)
    long["weight"] = long["eps"].abs()
    long["t"] = 0
    edges, labels = index_edges(long)
    meta = {"network_id": network_id, "domain": "biology", "source": "Costanzo et al. 2016, Data File S2",
            "builder": "signed_roles.builders.extra.costanzo_network", "screens": "+".join(screens),
            "sign": f"epsilon <= {EPSILON_NEGATIVE} negative, >= {EPSILON_POSITIVE} positive"}
    return SignedNetwork.from_edges(edges, labels, meta)


def remove_global_mode(corr: np.ndarray) -> np.ndarray:
    """Residual correlation after projecting out the leading eigenmode, the
    matrix analogue of global signal regression."""
    vals, vecs = np.linalg.eigh(corr)
    residual = corr - vals[-1] * np.outer(vecs[:, -1], vecs[:, -1])
    scale = 1 / np.sqrt(np.clip(np.diag(residual), 1e-12, None))
    return residual * np.outer(scale, scale)


def top_edges(corr: np.ndarray, density: float, t: int = 0) -> pd.DataFrame:
    iu, ju = np.triu_indices(corr.shape[0], k=1)
    r = corr[iu, ju]
    keep = np.argsort(-np.abs(r), kind="stable")[: max(1, int(density * len(r)))]
    keep = keep[r[keep] != 0]
    return pd.DataFrame({"u": iu[keep], "v": ju[keep], "sign": np.sign(r[keep]).astype(np.int8),
                         "weight": np.abs(r[keep]), "t": t})


def read_ersst(path: Path, start: str, end: str, max_lat: float, stride: int) -> pd.DataFrame:
    """Monthly SST anomalies (calendar-month climatology removed) on a
    subsampled grid of ocean cells with no missing month in [start, end]."""
    import h5py

    with h5py.File(path) as f:
        sst = f["sst"][:].astype(float)
        missing = float(np.ravel(f["sst"].attrs.get("missing_value", [np.nan]))[0])
        lat, lon = f["lat"][:], f["lon"][:]
        days = f["time"][:]
    sst[sst == missing] = np.nan
    dates = pd.Timestamp("1800-01-01") + pd.to_timedelta(days, unit="D")
    rows = np.flatnonzero((dates >= start) & (dates <= end))
    lat_idx = np.flatnonzero(np.abs(lat) <= max_lat)[::stride]
    lon_idx = np.arange(len(lon))[::stride]
    block = sst[np.ix_(rows, lat_idx, lon_idx)].reshape(len(rows), -1)
    names = [f"{lat[i]:+.0f}_{lon[j]:.0f}" for i in lat_idx for j in lon_idx]
    frame = pd.DataFrame(block, index=dates[rows], columns=names).dropna(axis=1, how="any")
    return frame - frame.groupby(frame.index.month).transform("mean")
