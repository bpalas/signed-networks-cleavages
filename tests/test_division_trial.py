import numpy as np
from signed_roles.plant import plant

from scripts.studies.division_trial import halves, inner, judge


def votes(camps, theta, rng, m=80):
    lean = rng.normal(0, 0.7, m)
    x = np.where(rng.random((len(camps), m)) < 1 / (1 + np.exp(-lean)), 1.0, -1.0)
    return plant(x, np.tile(camps, (m, 1)), theta, rng)


def similarity(u, w, theta, rng):
    ab, aa, bb = inner(halves(votes(u, theta, rng), rng), halves(votes(w, theta, rng), rng))
    return ab / np.sqrt(aa * bb)


def test_similarity_ignores_strength_and_names_but_sees_a_turn():
    rng = np.random.default_rng(1)
    u = np.repeat([1.0, -1.0], 8)
    w = np.tile([1.0, -1.0], 8)
    for theta in (2.0, 4.0):
        assert abs(similarity(u, u, theta, rng) - 1) < 0.15
        assert abs(similarity(u, -u, theta, rng) - 1) < 0.15
        assert abs(similarity(u, w, theta, rng)) < 0.25


def test_strength_is_centred_on_zero_without_a_division():
    rng = np.random.default_rng(2)
    u = np.repeat([1.0, -1.0], 6)
    null = [inner(*(halves(votes(u, 0.0, rng, 30), rng) for _ in range(2))) for _ in range(60)]
    null = np.array(null)
    assert (np.abs(null.mean(axis=0)) < 3.5 * null.std(axis=0) / np.sqrt(60)).all()


def test_abstains_when_either_side_is_no_stronger_than_the_null():
    import pandas as pd

    frame = pd.DataFrame(
        {
            "origin": 1,
            "scenario": ["tendencies", "stable", "stable"],
            "ab": [0.1, 0.5, 0.5],
            "aa": [0.1, 0.5, 0.5],
            "bb": [0.1, 0.5, 0.05],
        }
    )
    out = judge(frame)
    assert out.decided.tolist() == [False, True, False]
    assert out.similarity.isna().tolist() == [True, False, True]
