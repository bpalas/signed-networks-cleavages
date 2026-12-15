"""Signed networks from Netzschleuder CSV archives (edges.csv, nodes.csv per network)."""

from __future__ import annotations

import csv
import io
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from signed_roles.builders.public import collapse_directed, largest_component
from signed_roles.network import SignedNetwork


@dataclass
class NetzschleuderConfig:
    network_id: str
    collection: str
    domain: str
    relation: str
    sign_column: str
    nets: list[str] | None = None
    net_pattern: str | None = None
    period: str = "none"
    time_column: str | None = None
    label_column: str | None = None
    sign_mode: str = "value"
    threshold: float = 0.0
    symmetrization: str = "sum"
    largest_component: bool = False
    notes: list[str] = field(default_factory=list)


def natural_key(name: str) -> list:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name)]


def _header(raw: str) -> list[str]:
    return [name.strip() for name in raw.lstrip("#").split(",")]


def _rows(text: str) -> tuple[list[str], csv.reader]:
    handle = io.StringIO(text)
    first = handle.readline()
    return _header(first), csv.reader(handle)


def read_archive(path: Path, cfg: NetzschleuderConfig) -> pd.DataFrame:
    """Directed signed records (src, dst, value, time) with node labels from nodes.csv.

    Columns are taken by position from the start of each row, because some
    archives have unquoted commas in trailing free-text columns.
    """
    with zipfile.ZipFile(path) as archive:
        node_columns, node_rows = _rows(archive.read("nodes.csv").decode("utf-8", "replace"))
        label_at = node_columns.index(cfg.label_column) if cfg.label_column else 0
        # Missing labels fall back to the file-local index, prefixed by the network
        # name so that nodes of different snapshots are never merged.
        prefix = f"{path.name.removesuffix('.csv.zip')}:"
        labels = {row[0]: row[label_at] if cfg.label_column and row[label_at] else
                  (prefix + row[0] if cfg.label_column else row[0]) for row in node_rows if row}
        edge_columns, edge_rows = _rows(archive.read("edges.csv").decode("utf-8", "replace"))

    if cfg.sign_mode == "consensus":
        stim_at = edge_columns.index("consensus_stimulation")
        inhib_at = edge_columns.index("consensus_inhibition")
    else:
        sign_at = edge_columns.index(cfg.sign_column)
    time_at = edge_columns.index(cfg.time_column) if cfg.time_column else None

    records = []
    for row in edge_rows:
        if len(row) < 2:
            continue
        if cfg.sign_mode == "consensus":
            stim, inhib = row[stim_at] == "1" or row[stim_at] == "True", row[inhib_at] == "1" or row[inhib_at] == "True"
            value = 1.0 if stim and not inhib else -1.0 if inhib and not stim else 0.0
        elif cfg.sign_mode == "threshold":
            value = float(row[sign_at]) - cfg.threshold
        else:
            value = float(row[sign_at])
        time = float(row[time_at]) if time_at is not None else 0.0
        records.append((labels[row[0]], labels[row[1]], value, time))
    return pd.DataFrame(records, columns=["src", "dst", "value", "time"])


def select_files(raw_dir: Path, cfg: NetzschleuderConfig) -> list[Path]:
    files = sorted(raw_dir.glob("*.csv.zip"), key=lambda p: natural_key(p.name))
    if cfg.nets is not None:
        wanted = {f"{net}.csv.zip" for net in cfg.nets}
        files = [p for p in files if p.name in wanted]
    if cfg.net_pattern is not None:
        files = [p for p in files if re.fullmatch(cfg.net_pattern, p.name.removesuffix(".csv.zip"))]
    if not files:
        raise FileNotFoundError(f"no archives for {cfg.network_id} in {raw_dir}")
    return files


def build_netzschleuder_network(cfg: NetzschleuderConfig, raw_dir: Path, source: str) -> tuple[SignedNetwork, pd.DataFrame]:
    files = select_files(raw_dir, cfg)
    frames = []
    for order, path in enumerate(files):
        frame = read_archive(path, cfg)
        if cfg.period == "file":
            frame["year"] = order
        elif cfg.period == "time":
            frame["year"] = frame["time"].astype(int)
        else:
            frame["year"] = 0
        frames.append(frame)
    records = pd.concat(frames, ignore_index=True)
    by_period = cfg.period != "none"
    edges, labels, periods_seen = collapse_directed(records[["src", "dst", "value", "year"]], by_period,
                                                    cfg.symmetrization)
    if cfg.largest_component:
        edges, labels = largest_component(edges, labels)
    meta = {
        "network_id": cfg.network_id,
        "domain": cfg.domain,
        "source": source,
        "builder": "signed_roles.builders.netzschleuder",
        "relation": cfg.relation,
        "symmetrization": cfg.symmetrization,
        "largest_component": str(cfg.largest_component),
    }
    network = SignedNetwork.from_edges(edges, labels, meta)
    periods = (
        edges.groupby("t")
        .agg(n_edges=("sign", "size"), frac_negative=("sign", lambda s: float((s < 0).mean())))
        .reset_index()
    )
    if cfg.period == "file":
        periods["label"] = [files[periods_seen[t]].name.removesuffix(".csv.zip") for t in periods["t"]]
    else:
        periods["label"] = [str(periods_seen[t]) if by_period else "static" for t in periods["t"]]
    return network, periods
