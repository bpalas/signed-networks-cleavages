import numpy as np

from signed_roles.correlation_null import (
    factor_covariance,
    free_sign_loadings,
    marchenko_pastur_factors,
    nonnegative_loadings,
    simulate_returns,
)


def two_sector_correlation():
    loadings = np.zeros((10, 2))
    loadings[:5, 0] = 0.8
    loadings[5:, 1] = 0.8
    return factor_covariance(loadings)


def test_marchenko_pastur_counts_planted_factors():
    rng = np.random.default_rng(0)
    returns = simulate_returns(two_sector_correlation(), 2000, rng)
    assert marchenko_pastur_factors(np.corrcoef(returns, rowvar=False), 2000) == 2


def test_nonnegative_loadings_recover_positive_sectors():
    corr = two_sector_correlation()
    w = nonnegative_loadings(corr, 2)
    assert (w >= 0).all()
    assert np.abs(factor_covariance(w) - corr).max() < 0.02


def test_nonnegative_fit_cannot_produce_opposition():
    loadings = np.array([[0.8], [0.8], [0.8], [-0.8], [-0.8], [-0.8]])
    corr = factor_covariance(loadings)
    free = factor_covariance(free_sign_loadings(corr, 1))
    nonneg = factor_covariance(nonnegative_loadings(corr, 1))
    assert free[0, 3] < -0.5
    assert nonneg[0, 3] >= -1e-9
