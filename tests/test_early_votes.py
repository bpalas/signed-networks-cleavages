import numpy as np

from scripts.early_votes import informative, positive, posterior
from scripts.text_axis import activation, centred, pair_auc


def test_posterior_equals_bayesian_regression():
    rng = np.random.default_rng(0)
    x, votes = rng.normal(size=(12, 3)), rng.choice([-1.0, 1.0], 12)
    prior, noise = positive(np.diag([2.0, 1.0, 0.5])), 0.7
    mean, cov = posterior(x, votes, prior, noise)
    full = np.c_[np.ones(12), x]
    wide = np.zeros((4, 4))
    wide[0, 0], wide[1:, 1:] = 1, prior
    expected = np.linalg.inv(np.linalg.inv(wide) + full.T @ full / noise)
    np.testing.assert_allclose(cov, expected[1:, 1:], atol=1e-10)
    np.testing.assert_allclose(mean, (expected @ full.T @ votes / noise)[1:], atol=1e-10)


def test_chosen_actors_are_different_and_reduce_the_uncertainty():
    rng = np.random.default_rng(1)
    x, prior = rng.normal(size=(60, 3)), np.eye(3)
    pick = informative(x, prior, 1.0, 10)
    assert len(set(pick)) == 10
    chosen = np.trace(posterior(x[pick], np.ones(10), prior, 1.0)[1])
    others = [
        np.trace(posterior(x[rng.permutation(60)[:10]], np.ones(10), prior, 1.0)[1])
        for _ in range(20)
    ]
    assert chosen < min(others)


def test_scores_ignore_the_polarity_of_an_item():
    votes = np.array([[1, 1, 1, -1, -1, 0]], np.float32)
    basis = np.linalg.qr(np.random.default_rng(2).normal(size=(6, 2)))[0]
    one, other = (activation(centred(v), basis) for v in (votes, -votes))
    np.testing.assert_allclose(one, other, atol=1e-6)
    side = np.array([1, 1, 1, -1, -1, 1.0])
    assert pair_auc(votes[0], np.outer(side, side)) == 1
    assert pair_auc(-votes[0], np.outer(side, side)) == 1
