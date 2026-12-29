from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from signed_roles.b2 import Contrast, Topic, decide

PLAN = yaml.safe_load(
    (Path(__file__).parents[1] / "configs/experiments/chile_b2_v1.yaml").read_text()
)
A, B = PLAN["family"][:2]
T = Topic(6, 0.001, 30, 30, 120, True)
PAIR = Contrast((T, replace(T, gain_pp=3, p=0.01)), 0.8, True)


def test_joint_and_missing_tests_preserved():
    rows = decide(PLAN, {A: PAIR})
    assert rows[A] == {"p": 0.01, "p_holm": 0.05, "gain_pp": 3, "status": "respaldo"}
    assert rows[B]["p_holm"] == 1
    assert rows[B]["status"] == "indeterminado"


def test_holm_step_down_and_nonpositive_gain():
    second = replace(PAIR, topics=(T, replace(T, p=0.012, gain_pp=0)))
    rows = decide(PLAN, {A: PAIR, B: second})
    assert rows[B]["p_holm"] == 0.05
    assert rows[B]["status"] == "sin_respaldo"
    assert decide(PLAN, {B: second})[B]["p_holm"] == pytest.approx(0.06)


@pytest.mark.parametrize(
    "bad",
    [
        replace(PAIR, calibrated=False),
        replace(PAIR, power_lower=0.79),
        replace(PAIR, topics=(T, replace(T, positive=0))),
        replace(PAIR, topics=(T, replace(T, available=121))),
        replace(PAIR, topics=(T, replace(T, variable_null=False))),
    ],
)
def test_ineligible(bad):
    assert decide(PLAN, {A: bad})[A]["status"] == "indeterminado"


def test_bad_inputs():
    with pytest.raises(ValueError):
        decide(PLAN, {"unplanned": PAIR})
    with pytest.raises(ValueError):
        decide(PLAN, {A: replace(PAIR, topics=(T, replace(T, p=float("nan"))))})
