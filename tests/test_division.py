import numpy as np
from signed_roles.division import block, compare, layer
from signed_roles.plant import plant


def votes(camps, theta, rng, m=40, lean=0.0):
    p = 1 / (1 + np.exp(-(rng.normal(0, 0.7, m) + np.broadcast_to(lean, len(camps))[:, None])))
    return plant(np.where(rng.random(p.shape) < p, 1.0, -1.0), np.tile(camps, (m, 1)), theta, rng)


U = np.repeat([1.0, -1.0], 8)
W = np.tile([1.0, -1.0], 8)


def test_similarity_sees_the_division_and_not_its_strength_or_names():
    rng = np.random.default_rng(1)
    base = layer(block(votes(U, 4.0, rng), rng))
    for camps, theta, verdict in ((U, 2.0, "same"), (-U, 4.0, "same"), (W, 4.0, "different")):
        assert compare(base, layer(block(votes(camps, theta, rng), rng))).verdict == verdict


def test_tendencies_that_change_with_the_topic_are_not_a_division():
    rng = np.random.default_rng(2)
    p = []
    for _ in range(60):
        topics = [votes(U, 0.0, rng, 12, lean) for lean in (1.2 * U, -1.2 * U)]
        a = layer([b for x in topics for b in block(x, rng, sweeps=2)])
        p.append(compare(a, a).p_first)
    assert np.mean(np.array(p) <= 0.05) <= 0.15
    joined = layer(block(np.hstack(topics), rng))
    assert compare(joined, joined).p_first <= 0.05


def test_a_table_that_cannot_move_is_undetermined():
    rng = np.random.default_rng(3)
    fixed = np.where(np.arange(16)[:, None] < np.array([3, 6, 9]), 1.0, -1.0)
    other = layer(block(votes(U, 4.0, rng), rng))
    assert compare(layer(block(fixed, rng)), other).verdict == "undetermined"
    assert compare(None, other).verdict == "undetermined"


def test_each_comparison_draw_starts_from_the_same_hub(monkeypatch):
    from signed_roles import division

    starts = []
    x = np.array([[1, -1], [-1, 1], [1, -1], [-1, 1]], dtype=float)

    def reverse(table, *args):
        starts.append(table.copy())
        return -table

    monkeypatch.setattr(division, "plant", reverse)
    division.block(x, np.random.default_rng(24), draws=4)
    np.testing.assert_array_equal(starts, [x, -x, -x, -x, -x])


def test_off_diagonal_cosine_differs_from_full_projector_overlap():
    u = np.array([1, 1, -1, -1]) / 2
    w = np.array([1, -1, 1, -1]) / 2
    idx = np.triu_indices(len(u), 1)
    a, b = (np.outer(v, v)[idx] for v in (u, w))
    observed = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
    correction = ((u @ w) ** 2 - (u**2 @ w**2)) / np.sqrt((1 - sum(u**4)) * (1 - sum(w**4)))
    assert (u @ w) ** 2 == 0
    np.testing.assert_allclose([observed, correction], [-1 / 3, -1 / 3])
