"""Verify the published study from its aggregate rows, offline."""

import csv
import re
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pandas as pd
import pytest

from scripts.figures.cleavage_transfer import figure
from scripts.studies.cleavage_pilot import summarize
from scripts.un_transfer import holm

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "docs/studies/scotus"


def test_all_exclusions_and_published_summary():
    pairs = pd.read_csv(STUDY / "pairs.csv")
    assert len(pairs) == 30
    assert not pairs.duplicated(["origin", "first", "second"]).any()
    assert pairs.status.eq("ok").all()
    np.testing.assert_allclose(pairs.p, pairs[["a_p", "b_p"]].max(axis=1))
    np.testing.assert_allclose(pairs.holm, holm(pairs.p))
    for metric in ("gain", "excess"):
        both = pairs[[f"a_{metric}", f"b_{metric}"]]
        np.testing.assert_allclose(pairs[f"min_{metric}"], both.min(axis=1))
    assert (pairs.passes_null == ((pairs.holm <= 0.05) & (pairs.min_excess > 0))).all()
    expected = pd.read_csv(STUDY / "summary.csv")
    pd.testing.assert_frame_equal(
        pd.DataFrame(summarize(pairs)), expected, check_exact=False, atol=1e-7
    )
    report = (STUDY / "README.md").read_text(encoding="utf-8")
    for row in expected.itertuples():
        panel = pairs[pairs.origin == row.origin]
        counts = []
        for prefix, key in (("a", "first"), ("b", "second")):
            cases = panel[[key, f"{prefix}_evaluated", f"{prefix}_cases"]].copy()
            cases.columns = ["topic", "evaluated", "cases"]
            counts.append(cases)
        unique = pd.concat(counts).drop_duplicates()
        assert len(unique) == 6
        coverage = f"{unique.evaluated.sum()}/{unique.cases.sum()}"
        scores = [row.ba, row.prior_ba, row.rate_ba, row.null_ba]
        cells = [coverage] + [f"{v * 100:.2f} %".replace(".", ",") for v in scores]
        cells.extend([f"{row.both_vs_null}/15", f"{row.both_vs_rate}/15", str(row.partitions)])
        assert " | ".join(cells) in report


def test_figure_comes_from_the_public_table():
    with (STUDY / "pairs.csv").open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    svg = figure(rows)
    assert ElementTree.fromstring(svg).tag == "{http://www.w3.org/2000/svg}svg"
    assert svg == (STUDY / "transfer.svg").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="30 planned"):
        figure(rows[:-1])
    with pytest.raises(ValueError, match="Duplicate"):
        figure([*rows, rows[0]])


def test_research_entry_points_have_local_destinations():
    docs = ROOT / "docs"
    pages = [ROOT / name for name in ("README.md", "README.en.md", "CLAUDE.md")]
    pages.extend([docs / "spec.md", docs / "roadmap.md", docs / "research/status.md"])
    pages.extend((docs / "paper").glob("*.md"))
    pages.extend((docs / "studies").rglob("*.md"))
    for page in pages:
        for url in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
            path = url.partition("#")[0]
            if path and "://" not in path and not path.startswith("mailto:"):
                assert (page.parent / path).exists(), (page, url)
