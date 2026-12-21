from itertools import combinations

import numpy as np
import pandas as pd
import pytest

from scripts.un_transfer import blocks, evaluate, holm, permute, sensitivities


def test_pair_score_matches_explicit_pairs_with_abstention():
    votes = np.array([[1, 1, 1], [-1, 1, 1], [1, -1, 1], [np.nan, -1, 1]])
    pred = np.array([[1, -1, 1, 0], [-1, 1, -1, 0]])
    same, diff, valid = sensitivities(pred, votes)
    assert valid.tolist() == [True, True, False]
    for j in range(2):
        pairs = list(combinations(np.flatnonzero(np.isfinite(votes[:, j])), 2))
        for sign, got in ((1, same), (-1, diff)):
            hits = [
                (1 + sign * pred[0, u] * pred[0, v]) / 2
                for u, v in pairs
                if votes[u, j] * votes[v, j] == sign
            ]
            np.testing.assert_allclose(got[:, j], np.mean(hits))


def test_block_leakage_rejected():
    bad = pd.DataFrame({"unres": ["a", "a"], "event": [1, 2], "topic": ["hr", "nu"]})
    with pytest.raises(ValueError, match="shared"):
        blocks(bad)
    with pytest.raises(ValueError, match="Held topic"):
        evaluate({}, "hr", ["hr", "co"], 1)


def test_conditional_null_preserves_camps_within_each_stratum():
    labels = np.array([1, 1, -1, 1, -1])
    strata = np.array([0, 1, 0, 1, 0])
    samples = permute(np.random.default_rng(5), labels, strata)
    for s in [0, 1]:
        assert (samples[:, strata == s].sum(axis=1) == labels[strata == s].sum()).all()
    assert np.any(samples != labels)


def test_holm_order_and_cap():
    np.testing.assert_allclose(holm([0.02, 0.01, 0.9, 0.8]), [0.06, 0.04, 1, 1])
