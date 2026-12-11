import argparse
from pathlib import Path

import yaml

from signed_roles.builders.finance import (
    CorrelationNetworkConfig,
    build_correlation_network,
    read_french_daily,
)
from signed_roles.paths import CONFIGS, DATA_INTERIM, DATA_PROCESSED
from signed_roles.sources import fetch


def main() -> None:
    parser = argparse.ArgumentParser(description="Build signed correlation networks")
    parser.add_argument("--config", type=Path, default=CONFIGS / "finance_ff49.yaml")
    args = parser.parse_args()
    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    src = spec["source"]
    raw = fetch(src["url"], "finance", src["filename"], src["license"])

    returns = read_french_daily(raw, section=src["section"])
    interim = DATA_INTERIM / "finance"
    interim.mkdir(parents=True, exist_ok=True)
    returns.to_parquet(interim / f"{raw.stem}.returns.parquet")

    out_dir = DATA_PROCESSED / "finance"
    for entry in spec["networks"]:
        network, periods = build_correlation_network(returns, CorrelationNetworkConfig(**entry), src["url"])
        path = network.write(out_dir)
        periods.to_parquet(out_dir / f"{network.meta['network_id']}.periods.parquet", index=False)
        print(
            f"{path.name}: {network.n_nodes} nodes, {len(network.edges)} edges, "
            f"{len(periods)} periods, mean frac_negative {periods['frac_negative'].mean():.3f}"
        )


if __name__ == "__main__":
    main()
