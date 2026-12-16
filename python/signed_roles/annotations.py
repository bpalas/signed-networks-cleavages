"""Optional companions of a network (shared/schema.md): external node groups
for the anchoring clause (Cl4) and topic-labelled interactions for the
alignment clause (Cl2)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pyarrow as pa

from signed_roles.network import NetworkError, SignedNetwork, _read_arrow, _write_arrow

GROUP_SCHEMA = pa.schema([("node", pa.int64()), ("t", pa.int64()), ("group", pa.string())])
TOPIC_SCHEMA = pa.schema([("u", pa.int64()), ("v", pa.int64()), ("t", pa.int64()), ("sign", pa.int8()),
                          ("weight", pa.float64()), ("topic", pa.string())])


def companion(edges_path: Path, kind: str) -> Path:
    return edges_path.with_name(edges_path.name.replace(".edges.", f".{kind}."))


def write_groups(edges_path: Path, groups: pd.DataFrame) -> Path:
    """groups: node, t (-1 when fixed for every period), group."""
    n = SignedNetwork.read(edges_path).n_nodes
    frame = groups[["node", "t", "group"]].astype({"node": "int64", "t": "int64", "group": "string"})
    if frame.empty:
        raise NetworkError("no groups")
    if ((frame["node"] < 0) | (frame["node"] >= n)).any():
        raise NetworkError("group node index out of range")
    if frame.duplicated(["node", "t"]).any():
        raise NetworkError("node with two groups in the same period")
    path = companion(edges_path, "groups")
    _write_arrow(pa.Table.from_pandas(frame, schema=GROUP_SCHEMA, preserve_index=False), path)
    return path


def write_topics(edges_path: Path, topics: pd.DataFrame) -> Path:
    """topics: u, v, t, sign, weight, topic; one row per pair, period and topic."""
    n = SignedNetwork.read(edges_path).n_nodes
    frame = topics[["u", "v", "t", "sign", "weight", "topic"]].astype(
        {"u": "int64", "v": "int64", "t": "int64", "sign": "int8", "weight": "float64", "topic": "string"})
    if frame.empty:
        raise NetworkError("no topic edges")
    if (frame["u"] < 0).any() or (frame["v"] >= n).any() or (frame["u"] >= frame["v"]).any():
        raise NetworkError("topic edge out of range or unordered")
    if not frame["sign"].isin([-1, 1]).all() or (frame["weight"] <= 0).any():
        raise NetworkError("topic edge sign must be +1 or -1 and weight positive")
    if frame.duplicated(["u", "v", "t", "topic"]).any():
        raise NetworkError("duplicate topic edge")
    path = companion(edges_path, "topics")
    _write_arrow(pa.Table.from_pandas(frame, schema=TOPIC_SCHEMA, preserve_index=False), path)
    return path


def read_companion(edges_path: Path, kind: str) -> pd.DataFrame | None:
    path = companion(edges_path, kind)
    return _read_arrow(path).to_pandas() if path.exists() else None
