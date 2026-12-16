"""External node groups and topic layers for the DF4 clauses, read from the
same raw sources as the networks."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd

from signed_roles.builders.extra import TRAVIAN_DAYS, read_travian, travian_period
from signed_roles.builders.netzschleuder import _rows


def _positions(labels: list[str]) -> dict[str, int]:
    return {label: i for i, label in enumerate(labels)}


def rollcall_party(raw_dir: Path, labels: list[str], periods: pd.DataFrame) -> pd.DataFrame:
    """Voteview party_code of each senator in each congress; the network labels
    nodes by ICPSR id and numbers congresses in file order (periods.parquet)."""
    position = _positions(labels)
    rows = []
    for t, name in zip(periods["t"], periods["label"], strict=True):
        with zipfile.ZipFile(raw_dir / f"{name}.csv.zip") as archive:
            columns, reader = _rows(archive.read("nodes.csv").decode("utf-8", "replace"))
        icpsr_at, party_at = columns.index("icpsr"), columns.index("party_code")
        for row in reader:
            if row and row[icpsr_at] in position:
                rows.append((position[row[icpsr_at]], int(t), row[party_at]))
    return pd.DataFrame(rows, columns=["node", "t", "group"]).drop_duplicates(["node", "t"])


def ocean_basin(lat: float, lon: float) -> str:
    """Basin of a grid cell (lon in degrees east, 0 to 360) by coarse boxes:
    Indian between 20E and 120E south of 30N, Pacific from 120E to the
    Americas (290E, or 260E north of 8N to leave the Caribbean in the
    Atlantic), Atlantic elsewhere, Mediterranean included."""
    if 20 <= lon < 120 and lat < 30:
        return "indian"
    if 120 <= lon < (260 if lat > 8 else 290):
        return "pacific"
    return "atlantic"


def grid_basins(labels: list[str]) -> pd.DataFrame:
    """Fixed ocean basin of every 'lat_lon' grid label."""
    rows = []
    for node, label in enumerate(labels):
        lat, lon = (float(x) for x in label.split("_"))
        rows.append((node, -1, ocean_basin(lat, lon % 360)))
    return pd.DataFrame(rows, columns=["node", "t", "group"])


def travian_groups(root: Path, labels: list[str], period_days: int | None) -> pd.DataFrame:
    """Community (alliance) membership on the last day of each period. The
    files list members without a stable community id, so groups are only
    comparable within a period."""
    position = _positions(labels)
    last_day = {}
    for day in range(1, TRAVIAN_DAYS + 1):
        last_day[travian_period(day, period_days)] = day
    rows = []
    for t, day in sorted(last_day.items()):
        path = next((root / "Communities").glob(f"communities-*-{day}.txt"))
        for line_number, line in enumerate(path.read_text().splitlines()):
            members = line.split()
            if len(members) < 2:
                continue
            rows.extend((position[m], int(t), f"day{day}-c{line_number}") for m in members if m in position)
    return pd.DataFrame(rows, columns=["node", "t", "group"]).drop_duplicates(["node", "t"])


def travian_topics(root: Path, labels: list[str], period_days: int | None) -> pd.DataFrame:
    """One layer per interaction kind: attack (-), message (+), trade (+),
    weighted by the number of interactions of the pair in the period."""
    position = _positions(labels)
    events = read_travian(root)
    events["t"] = travian_period(events["day"], period_days)
    layers = events.groupby(["a", "b", "t", "kind"])["value"].agg(["first", "size"]).reset_index()
    layers["a"], layers["b"] = layers["a"].astype(str), layers["b"].astype(str)
    layers = layers[layers["a"].isin(position) & layers["b"].isin(position)]
    a, b = layers["a"].map(position), layers["b"].map(position)
    return pd.DataFrame({"u": a.where(a < b, b), "v": b.where(a < b, a), "t": layers["t"],
                         "sign": layers["first"], "weight": layers["size"].astype(float), "topic": layers["kind"]})
