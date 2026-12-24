"""Build noise, stable and realignment controls with all DF4 annotations."""

import argparse
from pathlib import Path

from signed_roles.annotations import write_groups, write_topics
from signed_roles.network import SignedNetwork
from simulate_multiplex import NODES, simulate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    for scenario in ("noise", "realignment", "stable"):
        layers, truth = simulate(0, scenario)
        meta = {
            "network_id": scenario,
            "domain": "synthetic",
            "source": "simulate_multiplex",
            "builder": "scripts/df4_controls.py",
        }
        net = SignedNetwork.from_edges(layers, list(map(str, range(NODES))), meta)
        edges = net.write(args.directory)
        write_topics(edges, layers)
        groups = truth[truth.topic == "A"].copy()
        groups["group"] = groups.node % 2 if scenario == "noise" else groups.block
        write_groups(edges, groups)


if __name__ == "__main__":
    main()
