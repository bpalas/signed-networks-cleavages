import argparse
import json
from pathlib import Path

import yaml

from signed_roles.builders.netzschleuder import NetzschleuderConfig, build_netzschleuder_network
from signed_roles.paths import CONFIGS, DATA_PROCESSED, ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description="Build signed networks from Netzschleuder archives")
    parser.add_argument("--config", type=Path, default=CONFIGS / "netzschleuder.yaml")
    parser.add_argument("--only", nargs="*", help="network ids to build")
    args = parser.parse_args()
    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    for entry in spec["networks"]:
        cfg = NetzschleuderConfig(**entry)
        if args.only and cfg.network_id not in args.only:
            continue
        raw_dir = ROOT / spec["raw_root"] / cfg.collection
        catalog = json.loads((raw_dir / "catalog.json").read_text(encoding="utf-8"))
        source = f"https://networks.skewed.de/net/{cfg.collection} (original: {catalog.get('url')})"
        network, periods = build_netzschleuder_network(cfg, raw_dir, source)
        out_dir = DATA_PROCESSED / cfg.domain
        path = network.write(out_dir)
        periods.to_parquet(out_dir / f"{cfg.network_id}.periods.parquet", index=False)
        e = network.edges
        print(f"{path.name}: {network.n_nodes} nodes, {len(e)} edges, {len(periods)} periods, "
              f"frac_negative {(e['sign'] < 0).mean():.3f}", flush=True)


if __name__ == "__main__":
    main()
