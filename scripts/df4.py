"""DF4 verdicts from Julia or Rust output: df4.py <outdir> <tests.csv>..."""

import argparse
from pathlib import Path

import pandas as pd
from signed_roles.df4 import clause_table, tested_units, verdicts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("tests", nargs="+", type=Path)
    args = parser.parse_args()
    rows = pd.concat([pd.read_csv(p, dtype={"unit": str}) for p in args.tests], ignore_index=True)
    args.outdir.mkdir(parents=True, exist_ok=True)
    tested_units(rows).to_csv(args.outdir / "df4_units.csv", index=False)
    clause_table(rows).to_csv(args.outdir / "df4_clauses.csv", index=False)
    table = verdicts(rows)
    table.to_csv(args.outdir / "df4_verdicts.csv", index=False)
    print(table.to_string(index=False, float_format=lambda x: f"{x:.2f}"))


if __name__ == "__main__":
    main()
