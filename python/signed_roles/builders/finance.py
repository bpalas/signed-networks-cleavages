from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal, stats

from signed_roles.network import SignedNetwork

FRENCH_49_DAILY_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "49_Industry_Portfolios_daily_CSV.zip"
)
# Kenneth French Data Library codes missing returns as -99.99 or -999.
FRENCH_MISSING = (-99.99, -999.0)


@dataclass
class CorrelationNetworkConfig:
    network_id: str
    window: str = "6MS"
    min_days: int = 100
    remove_market_mode: bool = True
    correction: str = "fdr"
    alpha: float = 0.05
    start: str | None = None
    end: str | None = None
    top_k: int | None = None
    detrend: bool = False
    domain: str = "finance"
    min_distance_km: float | None = None


EARTH_RADIUS_KM = 6371.0


def allowed_pairs(labels: list[str], cfg: CorrelationNetworkConfig) -> np.ndarray | None:
    """Upper-triangle mask of pairs at least min_distance_km apart; labels are
    "lat_lon" grid cells. Nearby cells correlate through spatial smoothness and
    would otherwise fill every top-k budget."""
    if cfg.min_distance_km is None:
        return None
    lat, lon = np.radians(np.array([[float(x) for x in label.split("_")] for label in labels])).T
    iu, ju = np.triu_indices(len(labels), k=1)
    h = (np.sin((lat[ju] - lat[iu]) / 2) ** 2
         + np.cos(lat[iu]) * np.cos(lat[ju]) * np.sin((lon[ju] - lon[iu]) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(h, 0, 1))) >= cfg.min_distance_km


def prepare_window(values: np.ndarray, cfg: CorrelationNetworkConfig) -> np.ndarray:
    if cfg.detrend:
        values = signal.detrend(values, axis=0)
    if cfg.remove_market_mode:
        values = remove_market_mode(values)
    return values


def read_french_daily(path: Path, section: int = 0) -> pd.DataFrame:
    """Parse a Kenneth French daily CSV (inside its zip) into percent returns.

    The file stacks several tables (value-weighted first, then equal-weighted),
    each introduced by a header row that starts with a comma.
    """
    with zipfile.ZipFile(path) as zf:
        text = zf.read(zf.namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    headers = [i for i, line in enumerate(lines) if line.startswith(",")]
    if section >= len(headers):
        raise ValueError(f"section {section} not found; file has {len(headers)}")
    start = headers[section]
    end = start + 1
    while end < len(lines) and lines[end].strip() and lines[end].split(",")[0].strip().isdigit():
        end += 1
    frame = pd.read_csv(io.StringIO("\n".join(lines[start:end])), skipinitialspace=True)
    frame = frame.rename(columns={frame.columns[0]: "date"})
    frame["date"] = pd.to_datetime(frame["date"].astype(str), format="%Y%m%d")
    frame = frame.set_index("date").astype(float)
    frame.columns = [c.strip() for c in frame.columns]
    return frame.mask(frame.isin(FRENCH_MISSING))


def remove_market_mode(returns: np.ndarray) -> np.ndarray:
    """Residuals after projecting out the leading principal component.

    Industry returns share a strong common factor; without removing it almost
    every correlation is positive and the network carries no conflict signal.
    """
    centered = returns - returns.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    market = vt[0]
    return centered - np.outer(centered @ market, market)


CORRECTIONS = ("fdr", "bonferroni")


def significant_pairs(pvals: np.ndarray, alpha: float, correction: str) -> np.ndarray:
    if correction == "bonferroni":
        return pvals < alpha / len(pvals)
    if correction == "fdr":
        return stats.false_discovery_control(pvals, method="bh") < alpha
    raise ValueError(f"correction must be one of {CORRECTIONS}")


def correlation_edges(
    returns: np.ndarray,
    alpha: float,
    market_removed: bool,
    correction: str = "fdr",
    top_k: int | None = None,
    allowed: np.ndarray | None = None,
) -> pd.DataFrame:
    n_days, n_assets = returns.shape
    corr = np.corrcoef(returns, rowvar=False)
    iu, ju = np.triu_indices(n_assets, k=1)
    if allowed is not None:
        iu, ju = iu[allowed], ju[allowed]
    r = np.clip(corr[iu, ju], -0.999999, 0.999999)
    # Fisher z test over all pairs; one extra dof lost when the market mode
    # was projected out.
    dof = n_days - 3 - int(market_removed)
    z = np.arctanh(r) * np.sqrt(max(dof, 1))
    pvals = 2 * stats.norm.sf(np.abs(z))
    if top_k is None:
        keep = significant_pairs(pvals, alpha, correction)
    else:
        # Fixed density: every window keeps the same number of edges, so
        # spectral statistics are comparable across windows.
        keep = np.zeros(len(r), dtype=bool)
        keep[np.argsort(-np.abs(r), kind="stable")[:top_k]] = True
    return pd.DataFrame(
        {
            "u": iu[keep],
            "v": ju[keep],
            "sign": np.sign(r[keep]).astype(np.int8),
            "weight": np.abs(r[keep]),
        }
    )


def build_correlation_network(
    returns: pd.DataFrame, cfg: CorrelationNetworkConfig, source: str
) -> tuple[SignedNetwork, pd.DataFrame]:
    data = returns.loc[cfg.start : cfg.end]
    data = data.dropna(axis=1, how="any")
    labels = list(data.columns)
    allowed = allowed_pairs(labels, cfg)
    frames, periods = [], []
    for _, chunk in data.groupby(pd.Grouper(freq=cfg.window)):
        if len(chunk) < cfg.min_days:
            continue
        values = prepare_window(chunk.to_numpy(), cfg)
        edges = correlation_edges(values, cfg.alpha, cfg.remove_market_mode, cfg.correction, cfg.top_k, allowed)
        edges["t"] = len(periods)
        frames.append(edges)
        periods.append(
            {
                "t": len(periods),
                "start": chunk.index.min(),
                "end": chunk.index.max(),
                "n_days": len(chunk),
                "n_edges": len(edges),
                "frac_negative": float((edges["sign"] < 0).mean()) if len(edges) else np.nan,
            }
        )
    if not frames:
        raise ValueError("no window has enough trading days")
    meta = {
        "network_id": cfg.network_id,
        "domain": cfg.domain,
        "source": source,
        "builder": "signed_roles.builders.finance",
        "window": cfg.window,
        "market_mode_removed": str(cfg.remove_market_mode),
        "detrended": str(cfg.detrend),
        "min_distance_km": str(cfg.min_distance_km),
        "edge_filter": f"top {cfg.top_k} by |r|" if cfg.top_k else f"fisher-z {cfg.correction} alpha={cfg.alpha}",
    }
    network = SignedNetwork.from_edges(pd.concat(frames, ignore_index=True), labels, meta)
    return network, pd.DataFrame(periods)
