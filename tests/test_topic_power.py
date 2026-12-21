"""The sign-switch shortcut must preserve the normalized and regularized estimates."""

import numpy as np
from scipy.sparse import csr_matrix, diags

from scripts.topic_power import dimensions, positions


def test_switching_matches_refit_on_restricted_panel():
    rng = np.random.default_rng(29)
    upper = np.triu(rng.choice([-1, 0, 1], size=(30, 30)), k=1)
    graph = csr_matrix(upper + upper.T, dtype=float)
    panel = np.arange(30) % 3 != 0
    axis = positions(graph, panel)
    switch = rng.choice([-1.0, 1.0], size=30)
    transform = diags(switch)
    refit = positions(transform @ graph @ transform, panel)
    shortcut = axis * switch[panel]
    np.testing.assert_allclose(
        dimensions(np.stack([axis, axis, shortcut])),
        dimensions(np.stack([axis, axis, refit])),
        atol=1e-8,
    )
