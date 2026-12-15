from __future__ import annotations

import gzip
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from signed_roles.network import SignedNetwork


@dataclass
class PublicNetworkConfig:
    network_id: str
    reader: str
    source_file: str
    domain: str
    period: str = "none"
    symmetrization: str = "sum"
    source_dir: str | None = None
    largest_component: bool = False
    min_year: int | None = None
    max_year: int | None = None
    year_stride: int | None = None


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


def read_edge_list(path: Path) -> pd.DataFrame:
    """Whitespace-separated "i j sign" lines (Aref 2018 signed network collection)."""
    frame = pd.read_csv(path, sep=r"\s+", header=None, names=["src", "dst", "value"], comment="#")
    frame["year"] = 0
    return frame.astype({"src": str, "dst": str})


def read_pajek_windows(path: Path) -> pd.DataFrame:
    """Pajek file with one "*Edges :k" block per time window; year = 1900 + k (Correlates of War)."""
    labels: dict[str, str] = {}
    rows, section, year = [], None, 0
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            if text.startswith("*"):
                header = text.lower()
                section = "vertices" if header.startswith("*vertices") else "edges"
                if section == "edges":
                    year = 1900 + int(text.split(":")[1].split()[0])
                continue
            parts = text.split()
            if section == "vertices":
                labels[parts[0]] = parts[1].strip('"')
            elif section == "edges":
                rows.append((labels[parts[0]], labels[parts[1]], float(parts[2]), year))
    return pd.DataFrame(rows, columns=["src", "dst", "value", "year"])


def read_graphml(path: Path) -> pd.DataFrame:
    """Signed GraphML with the sign stored as the only edge data value."""
    ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
    root = ET.parse(path).getroot()
    rows = [
        (edge.get("source"), edge.get("target"), float(edge.find("g:data", ns).text), 0)
        for edge in root.iter(f"{{{ns['g']}}}edge")
    ]
    return pd.DataFrame(rows, columns=["src", "dst", "value", "year"])


READERS = {"snap_bitcoin": read_snap_bitcoin, "snap_rfa": read_snap_rfa, "collectri": read_collectri,
           "edge_list": read_edge_list, "pajek_windows": read_pajek_windows, "graphml": read_graphml}


SYMMETRIZATIONS = ("sum", "negative_wins")


def collapse_directed(
    records: pd.DataFrame, by_period: bool, rule: str = "sum"
) -> tuple[pd.DataFrame, list[str], list[int]]:
    """Undirected signed edges per unordered pair (and period).

    sum: sign of the summed signs of all directed records, cancelling pairs
    dropped, weight = |sum|. negative_wins: any negative record makes the pair
    negative (the rule of Gallo et al. 2024), weight = 1.
    """
    if rule not in SYMMETRIZATIONS:
        raise ValueError(f"rule must be one of {SYMMETRIZATIONS}")
    data = records[(records["value"] != 0) & (records["src"] != records["dst"])].copy()
    labels = sorted(set(data["src"]) | set(data["dst"]))
    index = {label: i for i, label in enumerate(labels)}
    u = data["src"].map(index).to_numpy()
    v = data["dst"].map(index).to_numpy()
    data["u"], data["v"] = np.minimum(u, v), np.maximum(u, v)
    data["s"] = np.sign(data["value"]).astype(int)
    years = sorted(data["year"].unique()) if by_period else [0]
    data["t"] = data["year"].map({y: i for i, y in enumerate(years)}) if by_period else 0
    if rule == "negative_wins":
        agg = data.groupby(["u", "v", "t"], as_index=False)["s"].min()
        edges = pd.DataFrame({"u": agg["u"], "v": agg["v"], "sign": agg["s"], "weight": 1.0, "t": agg["t"]})
    else:
        agg = data.groupby(["u", "v", "t"], as_index=False)["s"].sum()
        agg = agg[agg["s"] != 0]
        edges = pd.DataFrame({"u": agg["u"], "v": agg["v"], "sign": np.sign(agg["s"]),
                              "weight": agg["s"].abs().astype(float), "t": agg["t"]})
    return edges, labels, [int(y) for y in years]


def largest_component(edges: pd.DataFrame, labels: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """Restrict to the largest connected component of the pooled graph and relabel."""
    n = len(labels)
    graph = coo_matrix((np.ones(len(edges)), (edges["u"], edges["v"])), shape=(n, n))
    _, component = connected_components(graph, directed=False)
    keep_nodes = np.flatnonzero(component == np.bincount(component).argmax())
    remap = np.full(n, -1)
    remap[keep_nodes] = np.arange(len(keep_nodes))
    kept = edges[remap[edges["u"].to_numpy()] >= 0].copy()
    kept["u"], kept["v"] = remap[kept["u"].to_numpy()], remap[kept["v"].to_numpy()]
    return kept, [labels[i] for i in keep_nodes]


def build_public_network(cfg: PublicNetworkConfig, raw_dir: Path, source: str) -> tuple[SignedNetwork, pd.DataFrame]:
    records = READERS[cfg.reader](raw_dir / cfg.source_file)
    if cfg.min_year is not None:
        records = records[records["year"] >= cfg.min_year]
    if cfg.max_year is not None:
        records = records[records["year"] <= cfg.max_year]
    if cfg.year_stride is not None:
        first = records["year"].min()
        records = records[(records["year"] - first) % cfg.year_stride == 0]
    by_period = cfg.period == "year"
    edges, labels, years = collapse_directed(records, by_period, cfg.symmetrization)
    if cfg.largest_component:
        edges, labels = largest_component(edges, labels)
    meta = {
        "network_id": cfg.network_id,
        "domain": cfg.domain,
        "source": source,
        "builder": "signed_roles.builders.public",
        "reader": cfg.reader,
        "symmetrization": cfg.symmetrization,
        "largest_component": str(cfg.largest_component),
    }
    network = SignedNetwork.from_edges(edges, labels, meta)
    periods = (
        edges.groupby("t")
        .agg(n_edges=("sign", "size"), frac_negative=("sign", lambda s: float((s < 0).mean())))
        .reset_index()
    )
    periods["year"] = [years[t] for t in periods["t"]] if by_period else 0
    return network, periods
