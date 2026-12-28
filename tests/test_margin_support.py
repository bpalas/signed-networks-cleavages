"""Compare the directed-cycle diagnostic with exact enumeration on small masked votes."""

from collections import Counter
from itertools import product

import numpy as np
import pytest
from signed_roles.margins import margin_support


def test_long_cycle_without_two_by_two_trades():
    x = np.array([[1, -1, np.nan], [np.nan, 1, -1], [-1, np.nan, 1]])
    assert margin_support(x) == (0, False)
    assert margin_support(x[:2]) == (0, True)
    assert margin_support([[1, -1], [-1, 1], [-1, 1]]) == (2, False)
    with pytest.raises(ValueError):
        margin_support([[1, 0]])


def test_singleton_equivalence_for_small_tables():
    masks = [
        np.ones((3, 3), dtype=bool),
        ~np.eye(3, dtype=bool),
        np.array([[1, 1, 0, 0], [0, 1, 1, 1], [1, 1, 0, 1]], dtype=bool),
    ]
    for mask in masks:
        tables = []
        for signs in product((-1, 1), repeat=int(mask.sum())):
            x = np.full(mask.shape, np.nan)
            x[mask] = signs
            key = (*np.nansum(x, axis=0), *np.nansum(x, axis=1))
            tables.append((key, x))
        counts = Counter(key for key, _ in tables)
        for key, x in tables:
            switches, unique = margin_support(x)
            assert unique == (counts[key] == 1)
            assert not (switches and unique)
