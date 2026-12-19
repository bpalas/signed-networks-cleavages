import numpy as np

from scripts.recovery import N, panel, predict, summarize


def test_aligned_stable_noiseless():
    graph, labels = panel(np.random.default_rng(5), 3, 1, 0)
    assert np.all(labels == labels[-1, 0])
    assert np.all(graph == graph.swapaxes(-1, -2))
    assert np.all(np.diagonal(graph, axis1=-1, axis2=-2) == 0)
    assert np.all(abs(graph).sum(axis=(-1, -2)) == 4 * N)
    assert np.all(graph * labels[:, :, :, None] * labels[:, :, None, :] >= 0)
    assert abs(predict(graph)[3] @ labels[-1, 0]) == N


def test_no_information_abstains():
    assert not predict(np.zeros((3, 3, N, N))).any()


def test_paired_design():
    a = summarize(1, 1, 0.3, 4)
    b = summarize(3, 1, 0.3, 4)
    assert a["time"] == b["time"]
    assert a["single"] == b["single"]
    assert a["topics_minus_time"] == a["topics"] - a["time"]
