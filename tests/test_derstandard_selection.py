import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_selection as sel
from tests.test_derstandard_war import simulate


def cases(rng, n=200):
    inner = rng.uniform(0.4, 1, (n, 2))
    data = pd.DataFrame(
        {
            "window": [f"{2013 + i // 40}S1" for i in range(n)],
            "subject": [f"s{i % 25}" for i in range(n)],
            "pairs": 1000,
            "conflict_chance": 0.4,
            "inner_pairs": 500,
            "inner_chance": 0.4,
            "inner_agree": inner[:, 0],
            "inner_conflict": inner[:, 1],
            "agree_precision": inner[:, 0] - 0.1,
            "conflict_precision": inner[:, 1] - 0.1,
        }
    )
    for camp in ("own", "general"):
        for sign in sel.SIGNS:
            data[f"{camp}_{sign}_said"] = 500
            data[f"{camp}_{sign}_hits"] = 500 * data[sign + "_precision"]
    return data


def test_calibration_corrects_optimism_without_the_future():
    data = cases(np.random.default_rng(1))
    out = sel.choose(data)
    assert not out.calibrated[:80].any()  # fewer than 50 earlier cases in the first two windows
    late = out[80:]
    good = (late.agree_precision >= 0.7) & (late.conflict_precision >= 0.7)
    assert (late.calibrated == good).mean() > 0.97
    assert out.direct.sum() > late.calibrated.sum()
    changed = data.copy()
    changed.loc[120:, ["agree_precision", "conflict_precision"]] = 0
    assert sel.choose(changed).calibrated[:160].equals(out.calibrated[:160])


def test_pooled_precision_and_verdict():
    data = cases(np.random.default_rng(2))
    high = data[(data.agree_precision > 0.75) & (data.conflict_precision > 0.75)]
    row = sel.pooled(high, np.random.default_rng(3))
    assert row["own_agree"] == pytest.approx(high.agree_precision.mean())
    assert row["good"] == len(high) and sel.verdict(row) == "solid"
    assert sel.verdict(sel.pooled(data, np.random.default_rng(3))) == "not achieved"


def test_wide_recovers_counts():
    signs = pd.DataFrame(
        [
            {
                "window": "w",
                "subject": "s",
                "camps": c,
                "pairs": 100,
                "conflict_chance": 0.4,
                "agree_chance": 0.6,
                "agree_precision": 0.8,
                "conflict_precision": 0.6,
                "agree_recall": 0.8,
                "conflict_recall": 0.6,
            }
            for c in ("own", "general")
        ]
    )
    row = sel.wide(signs).iloc[0]
    assert row.own_agree_hits == pytest.approx(48) and row.own_agree_said == pytest.approx(60)
    assert row.own_conflict_said == pytest.approx(40)


def test_rehearsal_uses_only_earlier_articles_to_learn():
    rng = np.random.default_rng(4)
    camp = np.repeat([-1, 1], 40)
    votes = simulate(rng, camp, "a", 600)
    votes["voter"] = votes.voter.str[1:].astype(int)
    code = pd.factorize(votes.article)[0]
    votes = votes.assign(subject="a", published=code)
    # After the cut votes carry no division, so the rehearsal must fail.
    cut = np.sort(code)[int(len(code) * 2 / 3)]
    late = votes.published >= cut
    stable = sel.rehearse(votes, "a", 80, np.random.default_rng(5))
    votes.loc[late, "sign"] = rng.choice([-1.0, 1.0], late.sum())
    broken = sel.rehearse(votes, "a", 80, np.random.default_rng(5))
    assert stable["pairs"] > 0
    assert stable["agree_precision"] > broken["agree_precision"] + 0.2
