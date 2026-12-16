import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from signed_roles.builders.finance import (
    CorrelationNetworkConfig,
    allowed_pairs,
    correlation_edges,
    prepare_window,
)
from signed_roles.correlation_null import (
    factor_covariance,
    free_sign_loadings,
    marchenko_pastur_factors,
    nonnegative_loadings,
    simulate_returns,
)
from signed_roles.network import SignedNetwork
from signed_roles.paths import CONFIGS, DATA_INTERIM, DATA_PROCESSED

LOADINGS = {"free": free_sign_loadings, "nonneg": nonnegative_loadings}
FF49_PANEL = DATA_INTERIM / "finance" / "49_Industry_Portfolios_daily_CSV.returns.parquet"


def main() -> None:
    parser = argparse.ArgumentParser(description="Factor-model nulls for signed correlation networks")
    parser.add_argument("--config", type=Path, default=CONFIGS / "finance_ff49.yaml")
    parser.add_argument("--network", default="ff49-semester-1990-2026")
    parser.add_argument("--replicates", type=int, default=20)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    cfg = CorrelationNetworkConfig(**next(n for n in spec["networks"] if n["network_id"] == args.network))
    panel = DATA_INTERIM / spec["panel"] if "panel" in spec else FF49_PANEL
    data = pd.read_parquet(panel).loc[cfg.start : cfg.end].dropna(axis=1, how="any")
    labels = list(data.columns)
    allowed = allowed_pairs(labels, cfg)
    windows = [chunk.to_numpy() for _, chunk in data.groupby(pd.Grouper(freq=cfg.window)) if len(chunk) >= cfg.min_days]

    rng = np.random.default_rng(args.seed)
    out_dir = DATA_PROCESSED / f"{cfg.domain}_null"
    for kind, loadings in LOADINGS.items():
        frames, periods = [], []
        for w, values in enumerate(windows):
            corr = np.corrcoef(prepare_window(values, CorrelationNetworkConfig(cfg.network_id, detrend=cfg.detrend,
                                                                               remove_market_mode=False)),
                               rowvar=False)
            k = marchenko_pastur_factors(corr, len(values))
            cov = factor_covariance(loadings(corr, k))
            fit_error = float(np.abs(np.triu(cov - corr, 1)).mean())
            for r in range(args.replicates):
                sim = prepare_window(simulate_returns(cov, len(values), rng), cfg)
                edges = correlation_edges(sim, cfg.alpha, cfg.remove_market_mode, cfg.correction, cfg.top_k, allowed)
                t = len(periods)
                edges["t"] = t
                frames.append(edges)
                periods.append({"t": t, "window": w, "replicate": r, "factors": k, "fit_error": fit_error,
                                "n_edges": len(edges), "frac_negative": float((edges["sign"] < 0).mean()) if len(edges) else np.nan})
        meta = {"network_id": f"{args.network}-null-{kind}", "domain": f"{cfg.domain}_null", "source": args.network,
                "builder": "signed_roles.correlation_null", "loadings": kind, "factors": "marchenko-pastur"}
        network = SignedNetwork.from_edges(pd.concat(frames, ignore_index=True), labels, meta)
        network.write(out_dir)
        table = pd.DataFrame(periods)
        table.to_parquet(out_dir / f"{meta['network_id']}.periods.parquet", index=False)
        print(f"{meta['network_id']}: {len(table)} networks, factors median {table.factors.median():.0f}, "
              f"fit error {table.fit_error.mean():.3f}, edges {table.n_edges.mean():.0f}, "
              f"frac_negative {table.frac_negative.mean():.3f}", flush=True)


if __name__ == "__main__":
    main()
