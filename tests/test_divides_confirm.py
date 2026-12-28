import json

import numpy as np
import pandas as pd
import pytest

from scripts import divides
from scripts import divides_confirm as confirm


@pytest.fixture(autouse=True)
def few_draws(monkeypatch):
    monkeypatch.setattr(divides, "DRAWS", 200)
    monkeypatch.setattr(confirm, "SHUFFLES", 500)


def changes(kept=0.93, jump=1.8, share=0.4, shifts=0.3, inside=1.05, slope=0.3):
    """A century and a half where some steps change the strength and the known shifts the sides."""
    rng, rows = np.random.default_rng(4), []
    for k, year in enumerate(range(1789, 1939, 2)):
        first = rng.uniform(0.15, 0.45)
        factor = np.exp(rng.normal(0, 0.05)) * (jump if rng.random() < share else 1)
        stays = kept + slope * (first - 0.3) + rng.normal(0, 0.02)
        stays = shifts if str(year) in confirm.SHIFTS else stays
        half = np.exp(np.log(inside) * rng.choice([-1, 1]))
        kinds = ("change", factor, stays), ("agenda", half, 0.95), ("control", 1 + k % 3 / 50, 1.0)
        for kind, f, q in kinds:
            row = {"system": "senate", "kind": kind, "from": str(year), "factor": f}
            row |= {"kept": q + rng.normal(0, 0.01), "strength_from": first}
            row |= {"strength_to": first * f, "factor_low": f * 0.85, "factor_high": f / 0.85}
            rows.append(row | {"kept_low": row["kept"] - 0.05, "kept_high": row["kept"] + 0.05})
    return divides.placed(pd.DataFrame(rows))


def distances(loss=(0.93, 0.89, 0.82), factor=1.0):
    rng, rows = np.random.default_rng(6), []
    for year in range(1789, 1939, 2):
        for years, q in zip((2, 4, 8), loss, strict=True):
            row = {"from": year, "years": years, "factor": factor}
            rows.append(row | {"kept": q + rng.normal(0, 0.02)})
    return pd.DataFrame(rows)


def results(d, far=None):
    return confirm.verdict(d, distances() if far is None else far).set_index("check").result


def test_everything_holds_when_only_weak_divisions_and_time_wear_the_sides():
    found = results(changes())
    assert found.pop("answer") == "the sides stay"
    assert (found == "holds").all()


def test_sides_that_change_with_the_strength_refute():
    found = results(changes(kept=0.6))
    assert found["1b sides stay"] == "fails"
    assert found["answer"] == "the sides change too"


def test_changes_that_the_agenda_also_makes_do_not_count():
    found = results(changes(jump=1.4, inside=1.4))
    assert found["1a strength changes"] != "holds"
    assert found["answer"] == "no answer"
    assert results(changes(jump=1.4))["1a strength changes"] == "holds"


def test_few_changes_give_no_answer():
    found = results(changes(jump=1, share=0))
    assert found["1b sides stay"] == "undetermined"
    assert found["answer"] == "no answer"


def test_a_bad_control_stops_the_reading():
    d = changes()
    d.loc[d.kind == "control", "kept"] -= 0.1
    assert results(d)["answer"] == "not interpretable"
    d = changes()
    same = d.kind == "control"
    d.loc[same, "kept"] = 0.7 + d.strength_from[same]
    assert results(d)["control, weak divisions"] == "fails"


def test_strong_divisions_that_lose_more_fail():
    assert results(changes(slope=-0.3))["2 weak divisions lose their sides"] == "fails"


def test_wear_only_looks_at_dates_of_equal_strength():
    name = "3 sides wear at equal strength"
    assert results(changes(), distances((0.9, 0.9, 0.9)))[name] == "undetermined"
    assert results(changes(), distances((0.8, 0.85, 0.9)))[name] == "fails"
    assert results(changes(), distances(factor=1.5))[name] == "undetermined"


def test_the_reserve_needs_the_seal_and_is_used_once(tmp_path, monkeypatch):
    protocol = tmp_path / "protocol.md"
    protocol.write_text("rules")
    monkeypatch.setattr(divides, "OUT", tmp_path)
    monkeypatch.setattr(confirm, "PROTOCOL", protocol)
    monkeypatch.setattr(confirm, "SEAL", tmp_path / "seal.json")

    def crash(*_):
        raise OSError("no network")

    monkeypatch.setattr(divides, "download", crash)
    with pytest.raises(SystemExit, match="not sealed"):
        confirm.main("confirm")
    confirm.seal()
    protocol.write_text("other rules")
    with pytest.raises(SystemExit, match="changed"):
        confirm.main("confirm")
    confirm.seal()
    with pytest.raises(OSError, match="no network"):
        confirm.main("confirm")
    # The broken run spent its seal. The next one stops before it touches the data.
    with pytest.raises(SystemExit, match="already opened"):
        confirm.main("confirm")
    confirm.seal()
    events = json.loads(confirm.SEAL.read_text())
    assert [e["event"] for e in events] == ["sealed", "sealed", "opened", "sealed"]
    assert set(events[-1]["sha256"]) >= {"protocol.md", "divides.py", "layer_bench.py"}
    (tmp_path / "confirm-tests.csv").write_text("")
    for run in (confirm.seal, lambda: confirm.main("confirm")):
        with pytest.raises(SystemExit, match="already used"):
            run()
