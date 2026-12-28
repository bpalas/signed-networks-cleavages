"""Support diagnostics for signed bipartite votes with fixed margins and missingness."""

import numpy as np
from scipy.sparse.csgraph import connected_components


def margin_support(votes):
    """Return the number of 2x2 switches and whether the observed table is unique.

    An arc from decision i to j witnesses a voter with + at i and - at j.
    Directed cycles lift to alternating closed walks on the bipartite graph,
    containing a flippable simple cycle. Conversely any difference between
    feasible tables conserves flow and decomposes into such cycles.
    """
    x = np.asarray(votes, dtype=float)
    if x.ndim != 2 or not np.all(np.isnan(x) | (np.abs(x) == 1)):
        raise ValueError("Expected binary votes or missing values")
    transitions = (x == 1).astype(np.int64).T @ (x == -1)
    switches = int(np.triu(transitions * transitions.T, k=1).sum())
    components = connected_components(
        transitions, directed=True, connection="strong", return_labels=False
    )
    return switches, components == x.shape[1]
