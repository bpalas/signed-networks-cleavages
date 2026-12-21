import numpy as np
import pandas as pd
from signed_roles.annotations import write_topics
from signed_roles.network import SignedNetwork

from scripts.temporal_null import load_panels, shuffle_errors


def test_whole_histories_stay_within_observation_patterns():
    errors = np.array([[1, 0, -1], [-1, 0, 1], [1, 1, 0], [-1, -1, 0], [0, 1, 0]])
    groups = [np.array([0, 1]), np.array([2, 3])]
    shuffled = shuffle_errors(errors, groups, np.random.default_rng(42))
    np.testing.assert_array_equal(shuffled == 0, errors == 0)
    assert sorted(map(tuple, shuffled)) == sorted(map(tuple, errors))
    assert not np.array_equal(shuffled, errors)


def test_shared_layers_count_once_with_different_local_indices(tmp_path):
    paths = []
    for name, labels, topics in [
        ("first", ["a", "b", "c"], "ABC"),
        ("second", ["b", "a", "c"], "BCD"),
    ]:
        meta = {"network_id": name, "domain": "test", "source": "test", "builder": "test"}
        rows = [(0, 1, t, topic, 1, 1.0) for t in [0, 1] for topic in topics]
        edges = pd.DataFrame(rows, columns=["u", "v", "t", "topic", "sign", "weight"])
        network = SignedNetwork.from_edges(edges.drop_duplicates("t"), labels, meta)
        path = network.write(tmp_path)
        write_topics(path, edges)
        paths.append(path)
    table, pairs, panels, years, n = load_panels(paths)
    assert table.shape == (1, 8)
    assert len(pairs) == 1 and len(panels) == 2
    assert years == [0, 1] and n == 2
