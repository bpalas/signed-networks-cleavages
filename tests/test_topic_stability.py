import pytest
from signed_roles.topic_stability import matched_jaccard, seed_stability


def test_relabel_and_reorder():
    assert matched_jaccard({"a": 1, "b": 3}, {"b": 5, "a": 4})[0] == {1: 1, 3: 1}


def test_split_and_merge_only_match_once():
    full = dict.fromkeys("abcd", 0)
    split = {"a": 1, "b": 1, "c": 2, "d": 2}
    one, two = matched_jaccard(full, split)
    assert one == {0: 0.5}
    assert sorted(two.values()) == [0, 0.5]


def test_noise_counts_in_union_but_cannot_match():
    assert matched_jaccard({"a": 1, "b": 1, "c": -1}, {"a": -1, "b": 2, "c": 2})[0] == {1: 1 / 3}
    assert matched_jaccard({"a": 1}, {"a": -1})[0] == {1: 0}
    assert matched_jaccard({"a": -1}, {"a": -1})[0] == {}


def test_maximum_total_rather_than_greedy():
    # Intersections [[3, 2], [2, 0]]. The two off-diagonal matches win.
    a = dict(zip("abcdefg", [0, 0, 0, 0, 0, 1, 1]))
    b = dict(zip("abcdefg", [2, 2, 2, 3, 3, 2, 2]))
    assert matched_jaccard(a, b)[0] == {0: 0.4, 1: 0.4}


@pytest.mark.parametrize("a,b", [({}, {}), ({"a": 1}, {"b": 1}), ({"a": -2}, {"a": 1})])
def test_invalid_panels(a, b):
    with pytest.raises(ValueError):
        matched_jaccard(a, b)


def test_five_seed_example():
    full = dict.fromkeys("abcd", 0)
    split = {"a": 1, "b": 1, "c": 2, "d": 2}
    runs = {7: full, 17: full, 27: split, 37: split, 47: dict.fromkeys("abcd", -1)}
    result = seed_stability(runs)
    assert result[7][0] == (0.5, 0)
    assert result[47] == {}
    del runs[47]
    with pytest.raises(ValueError):
        seed_stability(runs)
