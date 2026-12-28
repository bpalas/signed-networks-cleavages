import numpy as np
import pandas as pd

from scripts.topic_panel import YEARS, analyze, fixed_panels, weighted_accuracy


def test_fixed_panel_keeps_only_eligible_actors_in_every_block():
    panels = {}
    for y in YEARS:
        for t, n in [("a", 20), ("b", 19)]:
            panels[y, t] = pd.DataFrame({"z": 1}, index=[*range(n), y])
    fixed = fixed_panels(panels, ["a", "b"])
    assert set(fixed) == {(y, "a") for y in YEARS}
    assert all(p.index.tolist() == list(range(20)) for p in fixed.values())


def test_actor_weights_balance_both_signs():
    test = pd.DataFrame({"i": [0, 0, 1], "j": [1, 2, 2], "sign": [1, 1, -1]})
    p = pd.DataFrame({"z": [1, 1, -1]})
    w = np.array([[1, 1, 1], [1, 3, 1]])
    np.testing.assert_allclose(weighted_accuracy(test, p, w, p.index), [0.75, 0.875])


def test_directions_must_pass_in_every_period():
    topics = ["a", "b", "c"]
    edges, panels = {}, {}
    for y in YEARS:
        for i, t in enumerate(topics):
            panels[y, t] = pd.DataFrame({"z": [1] * 11 + [-1] * 12, "strata": 0})
            edges[y, t] = pd.DataFrame({"i": i, "j": range(3, 23), "sign": [1] * 10 + [-1] * 10})
    edges[2022, "c"] = edges[2022, "c"].iloc[:-1]
    out = analyze(edges, panels, topics)
    directions = out["directions"]
    assert set(directions.target) == {"a", "b"}
    assert (directions.groupby("year").size() == 4).all()
    np.testing.assert_allclose(out["contrasts"][["change", "low", "high"]], 0)
