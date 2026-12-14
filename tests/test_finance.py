import zipfile

import numpy as np
import pandas as pd
import pytest

from signed_roles.builders.finance import (
    CorrelationNetworkConfig,
    build_correlation_network,
    correlation_edges,
    read_french_daily,
    remove_market_mode,
)

FRENCH_SAMPLE = """This file was created using the 2026 CRSP database.

  Average Value Weighted Returns -- Daily
,Agric,Food ,Soda
19260701,   0.56,  -0.10, -99.99
19260702,  -0.20,   0.30,   0.10

  Average Equal Weighted Returns -- Daily
,Agric,Food ,Soda
19260701,   1.00,   2.00,   3.00
"""


def test_read_french_daily_sections_and_missing(tmp_path):
    path = tmp_path / "sample.zip"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("sample.csv", FRENCH_SAMPLE)
    vw = read_french_daily(path, section=0)
    assert list(vw.columns) == ["Agric", "Food", "Soda"]
    assert len(vw) == 2
    assert np.isnan(vw.loc["1926-07-01", "Soda"])
    ew = read_french_daily(path, section=1)
    assert ew.loc["1926-07-01", "Food"] == 2.0


def two_sector_returns(n_days=500, per_sector=10, seed=0):
    rng = np.random.default_rng(seed)
    market = rng.normal(size=n_days)
    sector = rng.normal(size=n_days)
    loadings = np.r_[np.ones(per_sector), -np.ones(per_sector)]
    noise = rng.normal(scale=0.5, size=(n_days, 2 * per_sector))
    return 2.0 * market[:, None] + 0.8 * np.outer(sector, loadings) + noise


def test_market_mode_hides_negative_edges_until_removed():
    returns = two_sector_returns()
    raw = correlation_edges(returns, alpha=0.01, market_removed=False)
    assert (raw["sign"] > 0).all()
    residual = correlation_edges(remove_market_mode(returns), alpha=0.01, market_removed=True)
    assert (residual["sign"] < 0).any()
    cross = (residual["u"] < 10) & (residual["v"] >= 10)
    assert (residual.loc[cross, "sign"] < 0).mean() > 0.9


def test_independent_noise_gives_almost_no_edges():
    rng = np.random.default_rng(1)
    edges = correlation_edges(rng.normal(size=(500, 30)), alpha=0.01, market_removed=False)
    assert len(edges) <= 2


def test_fdr_keeps_at_least_bonferroni_edges():
    returns = remove_market_mode(two_sector_returns(n_days=120, per_sector=15, seed=3))
    fdr = correlation_edges(returns, alpha=0.05, market_removed=True, correction="fdr")
    bonf = correlation_edges(returns, alpha=0.05, market_removed=True, correction="bonferroni")
    assert len(fdr) >= len(bonf)
    assert set(zip(bonf["u"], bonf["v"])) <= set(zip(fdr["u"], fdr["v"]))


def test_unknown_correction_is_rejected():
    with pytest.raises(ValueError, match="correction"):
        correlation_edges(np.zeros((10, 3)) + np.arange(30).reshape(10, 3), 0.05, False, "holm")


def test_build_correlation_network_by_semester():
    days = pd.bdate_range("2020-01-01", "2021-12-31")
    data = two_sector_returns(n_days=len(days))
    returns = pd.DataFrame(data, index=days, columns=[f"a{i}" for i in range(data.shape[1])])
    cfg = CorrelationNetworkConfig("test-fin", window="6MS", min_days=100)
    network, periods = build_correlation_network(returns, cfg, source="synthetic test")
    assert len(periods) == 4
    assert sorted(network.edges["t"].unique()) == [0, 1, 2, 3]
    assert (periods["frac_negative"] > 0.3).all()
    assert network.meta["market_mode_removed"] == "True"


def test_top_k_keeps_fixed_number_of_strongest_pairs():
    rng = np.random.default_rng(0)
    returns = rng.standard_normal((200, 8))
    returns[:, 1] = returns[:, 0] + 0.1 * rng.standard_normal(200)
    returns[:, 3] = -returns[:, 2] + 0.1 * rng.standard_normal(200)
    edges = correlation_edges(returns, 0.05, False, top_k=2)
    assert len(edges) == 2
    assert set(zip(edges["u"], edges["v"])) == {(0, 1), (2, 3)}
    assert sorted(edges["sign"]) == [-1, 1]
