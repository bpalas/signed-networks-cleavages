import numpy as np
import pytest
from scipy.linalg import hadamard

from scripts.robustness import DESIGNS, alignment, sensitivity
from scripts.topic_power import dimensions


@pytest.mark.parametrize("design,minimum", [("single", 0), ("distributed", 0.2)])
def test_matched_changes(design, minimum):
    vectors = dict(zip("ABCD", hadamard(8)[1:5], strict=True))
    before, after = [np.stack([vectors[s] for s in period]) for period in DESIGNS[design]]
    a, b, g = sensitivity(before, after)
    assert a == pytest.approx(6 / 15)
    assert b == pytest.approx(10 / 15)
    assert g.min() == pytest.approx(minimum)
    assert g.mean() == pytest.approx(b - a)


def test_relation_to_dimension_and_sign_invariance():
    x = np.random.default_rng(9).normal(size=(6, 20))
    d = dimensions(x[:, None, :])[0]
    assert alignment(x) == pytest.approx((6 / d - 1) / 5)
    x[1] *= -1
    assert alignment(x) == pytest.approx((6 / d - 1) / 5)


def test_constant_layer_rejected():
    with pytest.raises(ValueError, match="Constant"):
        alignment(np.ones((3, 9)))
