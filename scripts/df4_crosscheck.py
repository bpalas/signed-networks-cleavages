"""Compare a Rust DF4 run with its Julia rollback (docs/rust/r5.md).

    python scripts/df4_crosscheck.py results/r5-clean results/r5-rollback

Fails unless the verdicts are byte-identical, every row has a partner and no
decision changes after the multiple-comparison correction. Prints the largest
difference per clause and statistic.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

KEYS = ["network_id", "clause", "unit", "statistic"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rust", type=Path)
    parser.add_argument("julia", type=Path)
    args = parser.parse_args(argv)
    problems = []
    verdicts = [d / "df4_verdicts.csv" for d in (args.rust, args.julia)]
    if verdicts[0].read_bytes() != verdicts[1].read_bytes():
        problems.append("df4_verdicts.csv differs")
    for name in ["controls", "df4_units"]:
        a, b = (pd.read_csv(d / f"{name}.csv") for d in (args.rust, args.julia))
        pairs = a.merge(b, on=KEYS, how="outer", validate="1:1", indicator=True)
        unmatched = int((pairs["_merge"] != "both").sum())
        if unmatched:
            problems.append(f"{name}.csv: {unmatched} rows without a partner")
        print(f"{name}.csv: {len(pairs)} rows")
    pairs["delta"] = (pairs.obs_x - pairs.obs_y).abs()
    pairs["changes"] = pairs.significant_x != pairs.significant_y
    table = pairs.groupby(["clause", "statistic"]).agg(
        units=("unit", "size"), max_delta=("delta", "max"), changes=("changes", "sum")
    )
    print(table.to_string())
    if int(table.changes.sum()):
        problems.append(f"{int(table.changes.sum())} decisions change")
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
