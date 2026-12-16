"""Write the groups and topics companions of the networks that have them."""

import argparse

import pandas as pd
from signed_roles.annotations import write_groups, write_topics
from signed_roles.builders.annotations import (
    grid_basins,
    rollcall_party,
    travian_groups,
    travian_topics,
)
from signed_roles.network import SignedNetwork
from signed_roles.paths import DATA_PROCESSED, DATA_RAW


def report(path, frame, what):
    print(f"{path.name}: {len(frame)} {what}", flush=True)


def senate() -> None:
    edges = DATA_PROCESSED / "politics" / "us-senate-rollcall.edges.arrow"
    periods = pd.read_parquet(DATA_PROCESSED / "politics" / "us-senate-rollcall.periods.parquet")
    groups = rollcall_party(DATA_RAW / "netzschleuder" / "us_rollcall", SignedNetwork.read(edges).labels, periods)
    report(write_groups(edges, groups), groups, "node-period parties")


def travian() -> None:
    root = DATA_RAW / "travian"
    for network_id, days in (("travian-30d", None), ("travian-weekly", 7)):
        edges = DATA_PROCESSED / "games" / f"{network_id}.edges.arrow"
        labels = SignedNetwork.read(edges).labels
        groups = travian_groups(root, labels, days)
        report(write_groups(edges, groups), groups, "node-period communities")
        topics = travian_topics(root, labels, days)
        report(write_topics(edges, topics), topics, "layer edges")


def climate() -> None:
    paths = [*(DATA_PROCESSED / "climate").glob("*.edges.arrow"), *(DATA_PROCESSED / "climate_null").glob("*.edges.arrow")]
    for edges in sorted(paths):
        groups = grid_basins(SignedNetwork.read(edges).labels)
        report(write_groups(edges, groups), groups, "cell basins")


BUILDERS = {"senate": senate, "travian": travian, "climate": climate}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("only", nargs="*", choices=list(BUILDERS), default=list(BUILDERS))
    for name in parser.parse_args().only:
        BUILDERS[name]()


if __name__ == "__main__":
    main()
