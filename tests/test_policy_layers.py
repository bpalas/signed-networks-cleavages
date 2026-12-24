import pandas as pd
import pytest

from scripts.policy_layers import CUT, HYPOTHESES, LAYERS, NONE, assign, fingerprint
from scripts.review_policy_layers import CORE, draw


def test_every_hypothesis_belongs_to_exactly_one_category():
    used = [k for group in (*LAYERS.values(), *NONE.values()) for k in group]
    assert sorted(used) == sorted(HYPOTHESES)


def test_assignment_merges_categories_and_lets_politics_win():
    scores = pd.DataFrame(0.0, index=range(3), columns=list(HYPOTHESES))
    scores.loc[0, "energia"] = 0.9
    scores.loc[1, ["salud", "pelea"]] = 0.8, 0.95
    scores.loc[2, "salud"] = CUT - 0.01
    assert assign(scores).tolist() == ["recursos", "politica", "unknown"]


def test_version_one_is_frozen():
    # A different hash means the layers changed. Create a new VERSION instead.
    assert fingerprint() == "e429937976f9bcc6"


def test_draw_never_repeats_an_article_or_a_text():
    n = 1000
    pool = pd.DataFrame({"article_id": [i // 2 for i in range(n)], "text": [str(i // 4) for i in range(n)],
                         "layer": [CORE[i // 4 % 4] for i in range(n)]})  # fmt: skip
    cases = draw(pool, random=20, per_layer=10)
    assert len(cases) == 60
    assert cases.article_id.is_unique and cases.text.is_unique
    assert all(cases[cases.part.eq(k)].layer.eq(k).all() for k in CORE)
    with pytest.raises(ValueError):
        draw(pool, random=20, per_layer=200)
