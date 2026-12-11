from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.ipc as ipc

EDGE_SCHEMA = pa.schema(
    [
        ("u", pa.int64()),
        ("v", pa.int64()),
        ("sign", pa.int8()),
        ("weight", pa.float64()),
        ("t", pa.int64()),
    ]
)
NODE_SCHEMA = pa.schema([("node", pa.int64()), ("label", pa.string())])
REQUIRED_META = ("network_id", "domain", "source", "builder")


class NetworkError(ValueError):
    pass


@dataclass
class SignedNetwork:
    edges: pd.DataFrame
    labels: list[str]
    meta: dict[str, str] = field(default_factory=dict)

    @property
    def n_nodes(self) -> int:
        return len(self.labels)

    @classmethod
    def from_edges(
        cls,
        edges: pd.DataFrame,
        labels: list[str],
        meta: dict[str, str],
    ) -> SignedNetwork:
        df = edges.copy()
        if "weight" not in df:
            df["weight"] = 1.0
        if "t" not in df:
            df["t"] = 0
        lo = np.minimum(df["u"].to_numpy(), df["v"].to_numpy())
        hi = np.maximum(df["u"].to_numpy(), df["v"].to_numpy())
        df["u"], df["v"] = lo, hi
        df = df[["u", "v", "sign", "weight", "t"]].astype(
            {"u": "int64", "v": "int64", "sign": "int8", "weight": "float64", "t": "int64"}
        )
        net = cls(df.reset_index(drop=True), list(labels), dict(meta))
        net.validate()
        return net

    def validate(self) -> None:
        e = self.edges
        missing = [k for k in REQUIRED_META if k not in self.meta]
        if missing:
            raise NetworkError(f"missing metadata: {missing}")
        if e.empty:
            raise NetworkError("network has no edges")
        if (e["u"] < 0).any() or (e["v"] >= self.n_nodes).any():
            raise NetworkError("node index out of range")
        if (e["u"] >= e["v"]).any():
            raise NetworkError("self-loop or unordered pair")
        if not e["sign"].isin([-1, 1]).all():
            raise NetworkError("sign must be +1 or -1")
        if (e["weight"] <= 0).any():
            raise NetworkError("weight must be positive")
        if e.duplicated(["u", "v", "t"]).any():
            raise NetworkError("duplicate edge within a period")

    def write(self, directory: Path) -> Path:
        self.validate()
        directory.mkdir(parents=True, exist_ok=True)
        net_id = self.meta["network_id"]
        meta = {**self.meta, "n_nodes": str(self.n_nodes)}
        edges_path = directory / f"{net_id}.edges.arrow"
        table = pa.Table.from_pandas(self.edges, schema=EDGE_SCHEMA, preserve_index=False)
        _write_arrow(table.replace_schema_metadata(meta), edges_path)
        nodes = pa.table(
            {"node": np.arange(self.n_nodes, dtype=np.int64), "label": self.labels},
            schema=NODE_SCHEMA,
        )
        _write_arrow(nodes, directory / f"{net_id}.nodes.arrow")
        return edges_path

    @classmethod
    def read(cls, edges_path: Path) -> SignedNetwork:
        edges_table = _read_arrow(edges_path)
        meta = {k.decode(): v.decode() for k, v in (edges_table.schema.metadata or {}).items()}
        meta.pop("n_nodes", None)
        nodes_path = edges_path.with_name(edges_path.name.replace(".edges.", ".nodes."))
        labels = _read_arrow(nodes_path).column("label").to_pylist()
        net = cls(edges_table.to_pandas(), labels, meta)
        net.validate()
        return net


def _write_arrow(table: pa.Table, path: Path) -> None:
    with pa.OSFile(str(path), "wb") as sink, ipc.new_file(sink, table.schema) as writer:
        writer.write_table(table)


def _read_arrow(path: Path) -> pa.Table:
    with pa.memory_map(str(path), "r") as source:
        return ipc.open_file(source).read_all()
