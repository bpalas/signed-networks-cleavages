"""Signed networks with planted blocks and planted organizer/object roles.

Roles live in the same plane as the thesis taxonomy: degree on one axis and
alignment purity p_norm(i) = p(i) / g(i) on the other, where p(i) = x_i (A x)_i
and g(i) counts edges of i toward non-neutral nodes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from signed_roles.network import SignedNetwork

ROLES = ("organizer", "disputed", "loyal_periphery", "marginal")


@dataclass
class PlantedRolesConfig:
    network_id: str
    n_nodes: int = 1000
    mean_degree: float = 12.0
    neutral_fraction: float = 0.1
    role_shares: dict[str, float] = field(
        default_factory=lambda: {
            "organizer": 0.05,
            "disputed": 0.05,
            "loyal_periphery": 0.45,
            "marginal": 0.45,
        }
    )
    high_degree_factor: float = 8.0
    high_purity: float = 0.95
    low_purity: float = 0.55
    neutral_positive_prob: float = 0.5
    n_periods: int = 1
    block_flip_prob: float = 0.0
    seed: int = 0


def _assign_roles(cfg: PlantedRolesConfig, rng: np.random.Generator) -> np.ndarray:
    shares = np.array([cfg.role_shares[r] for r in ROLES], dtype=float)
    if not np.isclose(shares.sum(), 1.0):
        raise ValueError("role_shares must sum to 1")
    counts = np.floor(shares * cfg.n_nodes).astype(int)
    counts[-1] += cfg.n_nodes - counts.sum()
    roles = np.repeat(np.array(ROLES), counts)
    rng.shuffle(roles)
    return roles


def _sample_edges(theta: np.ndarray, n_edges: int, rng: np.random.Generator) -> np.ndarray:
    """Chung-Lu style: endpoints drawn proportional to theta, then simple-graph cleanup."""
    p = theta / theta.sum()
    draws = int(n_edges * 1.15) + 10
    u = rng.choice(theta.size, size=draws, p=p)
    v = rng.choice(theta.size, size=draws, p=p)
    keep = u != v
    pairs = np.unique(np.sort(np.stack([u[keep], v[keep]], axis=1), axis=1), axis=0)
    rng.shuffle(pairs)
    return pairs[:n_edges]


def _signs(
    pairs: np.ndarray,
    block: np.ndarray,
    purity: np.ndarray,
    neutral_positive_prob: float,
    rng: np.random.Generator,
) -> np.ndarray:
    u, v = pairs[:, 0], pairs[:, 1]
    bu, bv = block[u], block[v]
    assigned = (bu != 0) & (bv != 0)
    coherent_sign = np.where(bu == bv, 1, -1)
    coherent = rng.random(len(pairs)) < (purity[u] + purity[v]) / 2
    sign = np.where(coherent, coherent_sign, -coherent_sign)
    neutral_sign = np.where(rng.random(len(pairs)) < neutral_positive_prob, 1, -1)
    return np.where(assigned, sign, neutral_sign).astype(np.int8)


def generate(cfg: PlantedRolesConfig) -> tuple[SignedNetwork, pd.DataFrame]:
    rng = np.random.default_rng(cfg.seed)
    n = cfg.n_nodes
    roles = _assign_roles(cfg, rng)
    high_degree = np.isin(roles, ["organizer", "disputed"])
    high_purity = np.isin(roles, ["organizer", "loyal_periphery"])

    theta = rng.lognormal(mean=0.0, sigma=0.5, size=n)
    theta[high_degree] *= cfg.high_degree_factor
    purity = np.where(high_purity, cfg.high_purity, cfg.low_purity)

    block = rng.choice(np.array([-1, 1]), size=n)
    block[rng.random(n) < cfg.neutral_fraction] = 0

    n_edges = int(round(cfg.mean_degree * n / 2))
    frames, truth_frames = [], []
    for t in range(cfg.n_periods):
        if t > 0 and cfg.block_flip_prob > 0:
            flip = (block != 0) & (rng.random(n) < cfg.block_flip_prob)
            block = np.where(flip, -block, block)
        pairs = _sample_edges(theta, n_edges, rng)
        sign = _signs(pairs, block, purity, cfg.neutral_positive_prob, rng)
        frames.append(pd.DataFrame({"u": pairs[:, 0], "v": pairs[:, 1], "sign": sign, "t": t}))
        truth_frames.append(
            pd.DataFrame(
                {
                    "node": np.arange(n),
                    "t": t,
                    "block": block.copy(),
                    "role": roles,
                    "theta": theta,
                    "purity": purity,
                }
            )
        )

    meta = {
        "network_id": cfg.network_id,
        "domain": "synthetic",
        "source": "planted-roles signed block model",
        "builder": "signed_roles.builders.synthetic",
    }
    labels = [f"n{i}" for i in range(n)]
    network = SignedNetwork.from_edges(pd.concat(frames, ignore_index=True), labels, meta)
    return network, pd.concat(truth_frames, ignore_index=True)


def p_norm(edges: pd.DataFrame, block: np.ndarray) -> pd.DataFrame:
    """Reference p_norm for one period, used to check that planted roles are recoverable."""
    n = block.size
    u, v, s = edges["u"].to_numpy(), edges["v"].to_numpy(), edges["sign"].to_numpy()
    p = np.zeros(n)
    g = np.zeros(n)
    deg = np.zeros(n)
    for a, b in ((u, v), (v, u)):
        np.add.at(p, a, s * block[a] * block[b])
        np.add.at(g, a, (block[b] != 0).astype(float))
        np.add.at(deg, a, 1.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        pn = np.where((block != 0) & (g > 0), p / g, np.nan)
    return pd.DataFrame({"node": np.arange(n), "degree": deg, "g": g, "p_norm": pn})
