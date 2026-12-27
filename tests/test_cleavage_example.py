from itertools import permutations

import numpy as np

from scripts.cleavage_example import CASES, OUT, A, profile, render, signs


def test_same_graph_up_to_relabeling_but_different_transfer():
    orbit = {tuple(signs(z)) for z in permutations(A)}
    for layers in CASES.values():
        for z in layers:
            assert tuple(signs(z)) in orbit
            np.testing.assert_array_equal(signs(z), signs([-x for x in z]))
    assert [profile(layers) for layers in CASES.values()] == [(1.0, 1.0), (0.25, 1.0), (1.0, 0.25)]
    assert OUT.read_text() == render()
