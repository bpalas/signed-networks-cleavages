import argparse
from pathlib import Path

import yaml

from signed_roles.builders.synthetic import PlantedRolesConfig, generate
from signed_roles.paths import CONFIGS, DATA_PROCESSED


def main() -> None:
    parser = argparse.ArgumentParser(description="Build planted-roles synthetic networks")
    parser.add_argument("--config", type=Path, default=CONFIGS / "synthetic.yaml")
    args = parser.parse_args()
    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    out_dir = DATA_PROCESSED / "synthetic"
    for entry in spec["networks"]:
        network, truth = generate(PlantedRolesConfig(**entry))
        path = network.write(out_dir)
        truth.to_parquet(out_dir / f"{network.meta['network_id']}.truth.parquet", index=False)
        print(f"{path.name}: {network.n_nodes} nodes, {len(network.edges)} edges")


if __name__ == "__main__":
    main()
