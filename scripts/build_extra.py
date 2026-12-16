import argparse

import numpy as np
import pandas as pd
import yaml

from signed_roles.builders.extra import (
    costanzo_network,
    read_ersst,
    remove_global_mode,
    top_edges,
    travian_network,
)
from signed_roles.builders.finance import CorrelationNetworkConfig, build_correlation_network
from signed_roles.correlation_null import (
    factor_covariance,
    free_sign_loadings,
    marchenko_pastur_factors,
    nonnegative_loadings,
    simulate_returns,
)
from signed_roles.network import SignedNetwork
from signed_roles.paths import CONFIGS, DATA_INTERIM, DATA_PROCESSED, DATA_RAW

BRAIN_DENSITY = 0.10
# Group-average matrices carry no sample size; the null draws this many frames,
# one HCP resting-state run [verificar].
BRAIN_FRAMES = 1200


def write(network: SignedNetwork, domain: str) -> None:
    path = network.write(DATA_PROCESSED / domain)
    e = network.edges
    print(f"{path.name}: {network.n_nodes} nodes, {len(e)} edges, {e['t'].nunique()} periods, "
          f"negative {(e['sign'] < 0).mean():.3f}", flush=True)


def build_games() -> None:
    root = DATA_RAW / "travian"
    write(travian_network(root, None, "travian-30d"), "games")
    write(travian_network(root, 7, "travian-weekly"), "games")


def build_genetics() -> None:
    zip_path = DATA_RAW / "costanzo_sga" / "Data_File_S2_Raw_genetic_interaction_datasets_Matrix_format.zip"
    write(costanzo_network(zip_path, ("ExE",), "costanzo-exe"), "biology")
    write(costanzo_network(zip_path, ("NxN",), "costanzo-nxn"), "biology")
    write(costanzo_network(zip_path, ("ExE", "ExN", "NxN"), "costanzo-global"), "biology")


def brain_variants(corr: np.ndarray) -> dict[str, np.ndarray]:
    return {"raw": corr, "gsr": remove_global_mode(corr)}


def build_brain(replicates: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    for k in (100, 200, 400):
        corr = np.loadtxt(DATA_RAW / "hcp_brainspace" / f"schaefer_{k}_mean_connectivity_matrix.csv", delimiter=",")
        np.fill_diagonal(corr, 1.0)
        labels = [f"schaefer{k}_{i}" for i in range(k)]
        base = {"domain": "brain", "source": "BrainSpace HCP group-average FC",
                "builder": "scripts/build_extra.py", "edge_filter": f"top {BRAIN_DENSITY:.0%} by |r|"}
        for variant, matrix in brain_variants(corr).items():
            net_id = f"hcp-schaefer{k}-{variant}"
            write(SignedNetwork.from_edges(top_edges(matrix, BRAIN_DENSITY), labels,
                                           {**base, "network_id": net_id, "variant": variant}), "brain")
        factors = marchenko_pastur_factors(corr, BRAIN_FRAMES)
        for kind, loadings in (("free", free_sign_loadings), ("nonneg", nonnegative_loadings)):
            cov = factor_covariance(loadings(corr, factors))
            frames = {"raw": [], "gsr": []}
            for r in range(replicates):
                sim = np.corrcoef(simulate_returns(cov, BRAIN_FRAMES, rng), rowvar=False)
                for variant, matrix in brain_variants(sim).items():
                    frames[variant].append(top_edges(matrix, BRAIN_DENSITY, t=r))
            for variant, parts in frames.items():
                net_id = f"hcp-schaefer{k}-{variant}-null-{kind}"
                meta = {**base, "network_id": net_id, "domain": "brain_null", "variant": variant,
                        "loadings": kind, "factors": str(factors), "frames": str(BRAIN_FRAMES)}
                write(SignedNetwork.from_edges(pd.concat(parts, ignore_index=True), labels, meta), "brain_null")


def build_climate() -> None:
    config = CONFIGS / "climate_ersst.yaml"
    spec = yaml.safe_load(config.read_text(encoding="utf-8"))
    grid = spec["grid"]
    panel = read_ersst(DATA_RAW / "ersst" / "sst.mnmean.nc", grid["start"], grid["end"], grid["max_lat"],
                       grid["stride"])
    target = DATA_INTERIM / spec["panel"]
    target.parent.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(target)
    print(f"ersst panel: {panel.shape[0]} months x {panel.shape[1]} cells", flush=True)
    for entry in spec["networks"]:
        network, periods = build_correlation_network(panel, CorrelationNetworkConfig(**entry), "NOAA ERSST v5")
        write(network, "climate")
        periods.to_parquet(DATA_PROCESSED / "climate" / f"{network.meta['network_id']}.periods.parquet", index=False)


BUILDERS = {"games": build_games, "genetics": build_genetics, "climate": build_climate}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the non-political cleavage test networks")
    parser.add_argument("only", nargs="*", choices=[*BUILDERS, "brain"])
    parser.add_argument("--replicates", type=int, default=20)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    for name in args.only or [*BUILDERS, "brain"]:
        build_brain(args.replicates, args.seed) if name == "brain" else BUILDERS[name]()


if __name__ == "__main__":
    main()
