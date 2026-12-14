import argparse
import json
from pathlib import Path

import yaml

from signed_roles.builders.public import PublicNetworkConfig, build_public_network
from signed_roles.paths import CONFIGS, DATA_PROCESSED, ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description="Build signed networks from public datasets")
    parser.add_argument("--config", type=Path, default=CONFIGS / "public.yaml")
    args = parser.parse_args()
    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    for entry in spec["networks"]:
        cfg = PublicNetworkConfig(**entry)
        raw_dir = ROOT / spec["sources"][cfg.source_dir or cfg.domain]
        record = raw_dir / f"{cfg.source_file}.source.json"
        source = json.loads(record.read_text(encoding="utf-8"))["url"] if record.exists() else spec["archives"][cfg.source_dir]
        network, periods = build_public_network(cfg, raw_dir, source)
        out_dir = DATA_PROCESSED / cfg.domain
        path = network.write(out_dir)
        periods.to_parquet(out_dir / f"{cfg.network_id}.periods.parquet", index=False)
        e = network.edges
        print(f"{path.name}: {network.n_nodes} nodes, {len(e)} edges, {len(periods)} periods, "
              f"frac_negative {(e['sign'] < 0).mean():.3f}")


if __name__ == "__main__":
    main()
