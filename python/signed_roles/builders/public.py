from __future__ import annotations

import gzip
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from signed_roles.network import SignedNetwork


@dataclass
class PublicNetworkConfig:
    network_id: str
    reader: str
    source_file: str
    domain: str
    period: str = "none"
    min_year: int | None = None
    max_year: int | None = None


def read_snap_bitcoin(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, header=None, names=["src", "dst", "value", "time"])
    frame["year"] = pd.to_datetime(frame["time"], unit="s").dt.year
    return frame[["src", "dst", "value", "year"]].astype({"src": str, "dst": str})


def read_snap_rfa(path: Path) -> pd.DataFrame:
    """Parse SNAP wiki-RfA blocks (SRC/TGT/VOT/YEA lines); neutral votes are dropped."""
    records, current = [], {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line:
                if current:
                    records.append(current)
                current = {}
                continue
            key, _, value = line.partition(":")
            current[key] = value
    if current:
        records.append(current)
    frame = pd.DataFrame.from_records(records)
    frame = frame[(frame["SRC"] != "") & (frame["TGT"] != "")]
    frame = frame.rename(columns={"SRC": "src", "TGT": "dst"})
    frame["value"] = pd.to_numeric(frame["VOT"])
    frame["year"] = pd.to_numeric(frame["YEA"], errors="coerce")
    return frame[["src", "dst", "value", "year"]].dropna(subset=["year"]).astype({"year": int})


def read_collectri(path: Path) -> pd.DataFrame:
    """TF to target regulation; the sign is the consensus mode, ambiguous pairs dropped."""
    frame = pd.read_csv(path, sep="\t")
    stim = frame["consensus_stimulation"].astype(str) == "True"
    inhib = frame["consensus_inhibition"].astype(str) == "True"
    frame = frame[stim ^ inhib].copy()
    frame["value"] = np.where(stim[stim ^ inhib], 1, -1)
    frame["year"] = 0
    return frame.rename(columns={"source_genesymbol": "src", "target_genesymbol": "dst"})[
        ["src", "dst", "value", "year"]
    ]


READERS = {"snap_bitcoin": read_snap_bitcoin, "snap_rfa": read_snap_rfa, "collectri": read_collectri}


def collapse_directed(records: pd.DataFrame, by_period: bool) -> tuple[pd.DataFrame, list[str], list[int]]:
    """Undirected signed edges: per unordered pair (and period) the sign of the summed
    signs of all directed records; pairs that cancel out are dropped. weight = |sum|."""
    data = records[(records["value"] != 0) & (records["src"] != records["dst"])].copy()
    labels = sorted(set(data["src"]) | set(data["dst"]))
    index = {label: i for i, label in enumerate(labels)}
    u = data["src"].map(index).to_numpy()
    v = data["dst"].map(index).to_numpy()
    data["u"], data["v"] = np.minimum(u, v), np.maximum(u, v)
    data["s"] = np.sign(data["value"]).astype(int)
    years = sorted(data["year"].unique()) if by_period else [0]
    data["t"] = data["year"].map({y: i for i, y in enumerate(years)}) if by_period else 0
    agg = data.groupby(["u", "v", "t"], as_index=False)["s"].sum()
    agg = agg[agg["s"] != 0]
    edges = pd.DataFrame({"u": agg["u"], "v": agg["v"], "sign": np.sign(agg["s"]),
                          "weight": agg["s"].abs().astype(float), "t": agg["t"]})
    return edges, labels, [int(y) for y in years]


def build_public_network(cfg: PublicNetworkConfig, raw_dir: Path, source: str) -> tuple[SignedNetwork, pd.DataFrame]:
    records = READERS[cfg.reader](raw_dir / cfg.source_file)
    if cfg.min_year is not None:
        records = records[records["year"] >= cfg.min_year]
    if cfg.max_year is not None:
        records = records[records["year"] <= cfg.max_year]
    by_period = cfg.period == "year"
    edges, labels, years = collapse_directed(records, by_period)
    meta = {
        "network_id": cfg.network_id,
        "domain": cfg.domain,
        "source": source,
        "builder": "signed_roles.builders.public",
        "reader": cfg.reader,
        "symmetrization": "sign of summed directed signs; cancelling pairs dropped",
    }
    network = SignedNetwork.from_edges(edges, labels, meta)
    periods = (
        edges.groupby("t")
        .agg(n_edges=("sign", "size"), frac_negative=("sign", lambda s: float((s < 0).mean())))
        .reset_index()
    )
    periods["year"] = [years[t] for t in periods["t"]] if by_period else 0
    return network, periods
