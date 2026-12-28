import numpy as np
import pandas as pd
import pytest

pytest.importorskip("sklearn")
pytest.importorskip("xgboost")

from scripts import chile_integration as integration
from scripts import chile_validation as validation


def test_headline_needs_one_layer_and_confirmation_uses_the_quote():
    title = pd.Series(["Reforma de pensiones", "Pensiones y salud", "Nada", None])
    layer = validation.headline(title)
    assert layer[0] == "pensiones" and layer[1:].isna().all()
    layer = pd.Series(["pensiones", "salud"])
    text = pd.Series(["Discuten la jubilación", "Critica su candidatura"])
    assert validation.confirmed(layer, text).tolist() == [True, False]


def test_draw_is_balanced_and_uses_an_article_once():
    rows = [
        (a, f"q{a}", k, s)
        for a, (k, s) in enumerate([(k, s) for k in validation.CHILE for s in (1, -1, 0)] * 6)
    ]
    e = pd.DataFrame(rows + rows, columns=["article_id", "quote", "layer", "sign"])
    cases = validation.draw(e, per_sign=4, neutral=5)
    assert cases.article_id.is_unique and cases.caso.tolist() == list(range(1, len(cases) + 1))
    size = cases[cases.sign != 0].groupby(["layer", "sign"]).size()
    assert (size == 4).all() and len(size) == 16 and (cases.sign == 0).sum() == 5


def test_agreement_and_settling():
    from sklearn.metrics import cohen_kappa_score

    rng = np.random.default_rng(0)
    a, b = rng.choice(list("xyz"), 200), rng.choice(list("xyz"), 200, p=[0.6, 0.3, 0.1])
    b[:120] = a[:120]
    assert validation.kappa(a, b) == pytest.approx(cohen_kappa_score(a, b))
    one, two = pd.DataFrame({"t": ["x", "y", "z"]}), pd.DataFrame({"t": ["x", "z", "x"]})
    third = pd.DataFrame({"t": ["z"]}, index=[1])
    assert validation.settle(one, two, third, "t").tolist()[:2] == ["x", "z"]
    assert validation.settle(one, two, third, "t").isna().tolist() == [False, False, True]
    assert np.allclose(validation.wilson(24, 30), (0.6269, 0.9050), atol=1e-4)


def world(people=60, relations=4000):
    rng = np.random.default_rng(1)
    i, j = np.sort(rng.integers(0, people, (2, relations)), axis=0)
    layer = rng.choice(integration.LAYERS[:3], relations)
    window = rng.choice([2014, 2016], relations)
    e = pd.DataFrame({"window": window, "layer": layer, "i": i, "j": j, "sign": 1, "near": True})
    e["group"] = np.arange(len(e)) // 2
    return e[e.i != e.j].reset_index(drop=True), np.where(np.arange(people) % 2, 1, -1)


def test_votes_keep_the_sign_of_each_relation():
    e, camp = world()
    e["sign"] = camp[e.i] * camp[e.j]
    for (_, layers), (_, part) in zip(integration.votes(e, 3), e.groupby("window"), strict=True):
        items = [set(v.item) for v in layers.values()]
        assert len(set.union(*items)) == sum(map(len, items)) == len(part)
        for k, v in layers.items():
            product = pd.Series(v.sign).groupby(v.item).prod()
            assert product.sum() == part[part.layer == k].sign.sum()


def test_simulated_topics_share_a_side_or_have_their_own():
    e, camp = world()
    names = integration.LAYERS
    clean = pd.DataFrame(np.eye(len(names)), names, names)
    rng = np.random.default_rng(2)
    shared = integration.simulate(e, camp, clean, 0, 1, rng)
    assert (shared.sign == camp[e.i] * camp[e.j]).all()
    own = integration.simulate(e, camp, clean, 1, 1, rng)
    assert (own.groupby(["layer", "i", "j"]).sign.nunique() == 1).all()
    match = (own.sign == camp[e.i] * camp[e.j]).groupby(e.layer).mean()
    assert match.max() < 0.75
    noisy = integration.simulate(e, camp, clean, 0, 0.8, rng)
    assert (noisy.sign == shared.sign).mean() == pytest.approx(0.8, abs=0.03)


def test_calibration_interpolates_the_observed_auc():
    runs = pd.DataFrame({"fidelity": [0.7, 0.8, 0.9], "auc": [0.6, 0.7, 0.8]})
    assert integration.calibrate(runs, 0.65) == pytest.approx(0.75)
    assert integration.calibrate(runs, 0.95) == 0.9
