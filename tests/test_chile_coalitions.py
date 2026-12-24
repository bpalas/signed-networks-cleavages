import json

import pandas as pd
import pytest

from scripts import chile_coalitions as cc

PARTIES = {r["party"]: r for r in cc.config("parties.csv")}
RULES = cc.config("coalitions.csv")


def rec(party, start, end, kind="camara", pact=""):
    return cc.record(None, (party, pact), start, end, "x", kind)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ind-RN", ("IND", "RN")),
        ("Ind. pro PPD", ("IND", "PPD")),
        ("Ind.", ("IND", "")),
        ("Partido Demócrata Cristiano (Chile)", ("DC", "")),
        ("Cámara", None),
        ("Ind-Desconocido", None),
    ],
)
def test_party_labels(text, expected):
    assert cc.party(text) == expected


def test_midpoint_follows_change_of_government():
    assert cc.midpoint("2018H1") > "2018-03-11"
    assert cc.midpoint("2018H2") == "2018-10-01"


def test_every_rule_uses_a_known_party_and_source():
    for r in RULES:
        assert r["party"] in PARTIES and r["start"] < r["end"] and r["source"]
        assert r["pole"] == PARTIES[r["party"]]["pole"] or r["party"] == "DEM"


def test_a_party_has_one_coalition_at_a_time():
    for period in cc.PERIODS:
        day = cc.midpoint(period)
        for p in PARTIES:
            live = [r for r in RULES if r["party"] == p and r["start"] <= day < r["end"]]
            assert len(live) <= 1, (p, day)


def test_coalition_changes_with_time():
    names = [
        cc.coalition("PS", d, RULES, PARTIES)[0] for d in ("2015-04-01", "2018-04-01", "2022-04-01")
    ]
    assert names == ["Nueva Mayoría", "PS", "Socialismo Democrático"]


def test_evidence_levels_and_carry_limit():
    records = [rec("RN", "2014-03-11", "2018-03-10")]
    assert cc.at(records, None, "2015-04-01", PARTIES)[1] == "fechada"
    assert cc.at(records, None, "2020-10-01", PARTIES)[1] == "extendida"
    assert cc.at(records, None, "2024-10-01", PARTIES) == (None, "sin_etiqueta")


def test_no_label_before_the_party_exists():
    records = [rec("REP", "2020-01-01", "2022-03-10")]
    assert cc.at(records, rec("PNL", "", ""), "2018-10-01", PARTIES) == (None, "sin_etiqueta")


def test_independent_takes_pact_from_legislature_list():
    records = [
        rec("IND", "2022-03-11", "2026-03-10"),
        rec("IND", "2022-03-11", "2026-03-11", "lista", "RN"),
    ]
    assert cc.at(records, None, "2023-04-01", PARTIES)[0]["pact"] == "RN"


def test_namesakes():
    full = lambda s: frozenset(s.split())
    assert cc.namesakes(full("juan luis castro gonzalez"), full("juan castro prieto"))
    assert not cc.namesakes(full("pepe auth stewart"), full("pepe auth steward"))
    assert not cc.namesakes(full("gabriel boric font"), full("gabriel boric"))


def test_cells_and_dates():
    text = '{|\n|-\n|rowspan="2"|[[A B|A B C]] || [[Partido X|UDI]] || 11 de marzo de 2014-11 de mayo de 2015\n|-'
    row = next(r for r in cc.cells(text) if len(r) > 3)
    assert cc.party(cc.shown(row[2])) == ("UDI", "")
    assert cc.dates(row[3]) == ("2014-03-11", "2015-05-11")


def test_roster_never_reads_signs(tmp_path):
    e = pd.DataFrame(
        {
            "period": ["2014H1"],
            "from_aid": [1.0],
            "to_aid": [2.0],
            "from_type": ["roster_actor"],
            "to_type": ["non_roster_actor"],
            "from_name": ["A B"],
            "to_name": ["C D"],
        }
    )
    e.to_parquet(tmp_path / "e.parquet")  # no sign column: reading it would fail
    names, seen = cc.roster(tmp_path / "e.parquet")
    assert names.to_dict() == {1: "A B"} and seen.mentions.tolist() == [1]


def test_infobox_years(monkeypatch):
    text = "| partido = [[Unión Demócrata Independiente]] {{small|(1996-2016)}}<br/>Independiente (2016-2019)\n"
    out = list(cc.infoboxes({"Ana Soto": {"text": text}}))
    assert [(r["party"], r["start"], r["end"]) for r in out] == [
        ("UDI", "1996-07-01", "2016-06-30"),
        ("IND", "2016-07-01", "2019-06-30"),
    ]
    assert json.dumps(out[0]["source"]) == '"Ana Soto"'
