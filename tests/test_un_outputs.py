"""Check the published UN aggregates offline, retaining all planned exclusions."""

import csv
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.figures.un_reliability import figure
from scripts.studies.un_cleavage import AREAS, summarize
from scripts.studies.un_reliability import ORIGINS, reliability
from scripts.un_transfer import holm

UN = Path(__file__).resolve().parents[1] / "docs/studies/un"


def test_joint_decision_and_mobility():
    pairs = pd.read_csv(UN / "pairs.csv")
    expected = [(t, a, b) for t in ORIGINS for a, b in combinations(AREAS, 2)]
    assert list(pairs[["origin", "first", "second"]].itertuples(index=False, name=None)) == expected
    np.testing.assert_allclose(pairs.p, pairs[["a_p", "b_p"]].max(axis=1))
    np.testing.assert_allclose(pairs.holm, holm(pairs.p))
    assert (pairs.passes_null == (pairs.holm.le(0.05) & pairs.min_excess.gt(0))).all()
    assert pairs.min_gain.count() == 55 and (pairs.min_gain > 1e-12).sum() == 39
    assert pairs.status.eq("ok").sum() == 8 and pairs.passes_null.sum() == 2
    assert (pairs.passes_null & pairs.min_gain.gt(1e-12)).sum() == 1
    unique, missing = 0, 0
    for s in ("a", "b"):
        supported = pairs[pairs[f"{s}_evaluated"] > 0]
        missing += len(pairs) - len(supported)
        exact = supported[f"{s}_unique_table"].eq(True)
        unique += int(exact.sum())
        assert (exact == supported[f"{s}_status"].eq("immobile null")).all()
        assert supported.loc[exact, f"{s}_switches"].eq(0).all()
    assert (unique, missing) == (65, 5)
    long = pd.read_csv(UN / "long-run.csv")
    pd.testing.assert_frame_equal(
        long[["origin", "first", "second", "status", "passes_null"]],
        pairs[["origin", "first", "second", "status", "passes_null"]],
    )


def test_rebuild_summary_and_reliability_figure():
    pairs = pd.read_csv(UN / "pairs.csv")
    coverage = pd.read_csv(UN / "coverage.csv")
    assert coverage["all"].sum() == 1115 and coverage.new.sum() == 335
    assert coverage.loc[coverage.block >= 2000, "new"].sum() == 205
    for name, expected in (("summary", summarize(pairs)), ("reliability", reliability(pairs))):
        pd.testing.assert_frame_equal(
            pd.read_csv(UN / f"{name}.csv"), expected, check_exact=False, atol=1e-8
        )
    with (UN / "reliability.csv").open(encoding="utf-8") as f:
        assert figure(csv.DictReader(f)) == (UN / "reliability.svg").read_text(encoding="utf-8")
