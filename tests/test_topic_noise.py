import numpy as np
import pandas as pd
import pytest

from scripts.chile_quality import audit_articles
from scripts.chile_v5 import fit
from scripts.topic_noise import assess, refit


def test_refit_matches_regularized_axis_and_drops_low_degree():
    i, j = np.triu_indices(8, 1)
    signs = np.where((i < 3) == (j < 3), 1, -1)
    signs[(j == 7) & (i > 2)] = 0
    z = refit(8, i, j, signs)
    expected = (
        fit(pd.DataFrame({"i": i, "j": j, "sign": signs}).query("sign!=0"))
        .z.reindex(range(8), fill_value=0)
        .to_numpy()
    )
    np.testing.assert_array_equal(np.outer(z, z), np.outer(expected, expected))
    assert z[-1] == 0


def test_lost_and_reassigned_sum_to_total_change():
    y = np.array([1, 1, -1, -1])
    old = np.array([1, -1, -1, -1])
    new = np.array([0, 1, 1, -1])
    coverage, base, score, lost, changed, paired, matched = assess(y, old, new)
    assert coverage == base == 0.75
    assert score == 0.625 and score - base == lost + changed
    assert paired == 0.75 and matched == 0.5


def test_audit_preserves_articles_without_records_and_reversed_ties():
    a = pd.DataFrame({"article_id": [1, 2, 3], "period": ["2014-H1", "2014-H1", "2018-H1"]})
    e = pd.DataFrame(
        {
            "article_id": 1,
            "period": "2014-H1",
            "from_aid": [1, 2, 3, None],
            "to_aid": [2, 1, 3, 4],
            "from_type": "roster_actor",
            "to_type": "roster_actor",
            "sign": [1, -1, 1, 1],
            "quote_verbatim": True,
        }
    )
    r = audit_articles(a, e)
    assert r.no_edges.tolist() == [1, 1]
    assert r.no_signed_roster.tolist() == [1, 1]
    assert r.signed_roster.tolist() == [2, 0]
    assert r.article_pairs.tolist() == r.ties.tolist() == r.mixed_pairs.tolist() == [1, 0]
    assert r.self_loops.tolist() == r.missing_ids.tolist() == [1, 0]
    with pytest.raises(ValueError, match="Unmatched"):
        audit_articles(a, e.assign(period="2015-H1"))
