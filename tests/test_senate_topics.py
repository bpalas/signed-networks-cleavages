import pandas as pd
import pytest

from scripts import senate_topics as st

XML = b"""<billStatus><bill><title>Energy Act</title><policyArea><name>Energy</name></policyArea>
<titles><item><title>A bill to save energy.</title></item></titles>
<actions><item><recordedVotes>
<recordedVote><rollNumber>7</rollNumber><chamber>Senate</chamber>
<sessionNumber>1</sessionNumber></recordedVote>
<recordedVote><rollNumber>8</rollNumber><chamber>House</chamber>
<sessionNumber>1</sessionNumber></recordedVote>
</recordedVotes></item></actions></bill></billStatus>"""


def test_only_bills_and_resolutions_are_parsed():
    assert st.parse_bill("SCONRES70") == ("sconres", 70)
    assert st.parse_bill("HR1") == ("hr", 1)
    assert st.parse_bill("PN1393") is None
    assert st.parse_bill("TREATYDOC1115") is None
    assert st.parse_bill(float("nan")) is None


@pytest.mark.parametrize(
    ("question", "number", "description", "expected"),
    [
        ("On the Cloture Motion", "PN2", "", "nomination"),
        ("On the Cloture Motion", "S5", "A bill to save energy.", "cloture"),
        ("On the Motion for Attendance", "S5", "", "attendance"),
        ("Guilty or Not Guilty (Article I)", "HRES755", "", "impeachment"),
        ("On the Resolution of Ratification", "TREATYDOC1115", "", "treaty"),
        ("On the Conference Report", "HR1", "", "passage"),
        ("On the Motion to Table", "S5", "To strike title II.", "amendment"),
        ("On the Motion to Table", "S5", "A bill to save energy.", "procedural"),
        ("On the Motion", "HR83", "To require the Secretary to plan.", "procedural"),
    ],
)
def test_vote_types(question, number, description, expected):
    titles = ["To require the Secretary to plan."]
    assert st.vote_type(question, number, description, float("nan"), titles) == expected


def test_status_gives_the_area_and_only_senate_roll_calls():
    record = st.read_status(XML)
    assert (record["area"], record["title"]) == ("Energy", "Energy Act")
    assert list(st.senate_rolls(XML)) == [(1, 7)]


def test_link_check():
    assert st.link_check("108-s-5", {"108-s-5", "108-hr-1"}) == "confirmed"
    assert st.link_check("108-s-5", {"108-hr-1"}) == "other_bill"
    assert st.link_check("108-s-5", ()) == "not_listed"


def test_topics_of_another_bill_repeated_codes_and_shifted_congresses_are_discarded(tmp_path):
    path = tmp_path / "votes.csv"
    path.write_text(
        "congress,chamber,rollnumber,bill_number ,pap_majortopic\n"
        "110,2,1,S5,8\n"  # same bill
        "110,2,2,HR9,3\n"  # another bill
        "110,2,3,5,8\n"  # digits only
        "110,2,4,S5,8\n110,2,4,S5,16\n"  # two topics
        "110,1,5,S5,8\n"  # House
        "83,2,1,S5,8\n118,Senate,1,S5,8\n"
    )
    calls = pd.DataFrame({"congress": [110] * 5 + [83, 118], "rollnumber": [1, 2, 3, 4, 5, 1, 1],
                          "bill_number": "S5"})  # fmt: skip
    codes = st.read_agenda_votes(path, calls)
    assert codes.dropna().to_dict() == {(110, 1): 8, (110, 3): 8}


def test_member_votes_leave_out_the_president_and_must_add_up(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "CONGRESSES", [110])
    path = tmp_path / "votes.csv"
    path.write_text(
        "congress,rollnumber,icpsr,cast_code\n"
        "110,1,1,1\n110,1,2,6\n110,1,3,9\n110,1,4,2\n110,1,5,0\n110,1,99910,1\n"
    )
    files = {"S110_votes.csv": path}
    calls = pd.DataFrame({"congress": [110], "rollnumber": [1], "yea_count": [1], "nay_count": [1]})
    votes = st.member_votes(files, calls)
    assert dict(zip(votes.icpsr, votes.vote, strict=True)) == {1: 1, 2: -1, 3: 0, 4: 0}
    with pytest.raises(ValueError, match="yea_count"):
        st.member_votes(files, calls.assign(yea_count=2))


def test_an_area_needs_fifteen_contested_votes_and_more_than_one_bill():
    votes = pd.DataFrame({"policy_area": ["Health"] * 16 + ["Energy"] * 15 + ["Labor"] * 14,
                          "bill": ["a", "b"] * 8 + ["c"] * 15 + ["d"] * 14})  # fmt: skip
    counts, spread = st.enough(votes, "policy_area")
    assert counts.to_dict() == {"Health": 16, "Energy": 15}
    assert spread == ["Health"]


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        ("SRE99", ("sres", 99)),
        ("SR358", ("sres", 358)),
        ("SJRE120", ("sjres", 120)),
        ("SJ58", ("sjres", 58)),
        ("HJR638", ("hjres", 638)),
        ("HRJ1139", ("hjres", 1139)),
        ("SCR98", ("sconres", 98)),
        ("HCRES315", ("hconres", 315)),
        ("HRE78", ("hres", 78)),
        ("EXP1", None),
    ],
)
def test_early_records_shorten_resolutions(number, expected):
    assert st.parse_bill(number) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("HR. 7152.  ERVIN AMEND. TO STRIKE TITLE VII.", ("hr", 7152)),
        ("TO AMEND S. CON. RES. 32 BY REDUCING OUTLAYS.", ("sconres", 32)),
        ("TO ADOPT SC RES 27, ON TRADE.", ("sconres", 27)),
        ("TO TABLE SJ RES 90.", ("sjres", 90)),
        ("TO PASS H.R. 2480, THE HOUSE VERSION OF S. 1426.", ("hr", 2480)),
        ("TO CUT KENNEDY'S 10 MILLION AND THE U.S. 5 PERCENT SHARE.", None),
        ("TO CONFIRM THE NOMINATION OF WARREN BURGER.", None),
        (float("nan"), None),
    ],
)
def test_the_text_of_a_vote_names_its_bill(text, expected):
    assert st.named_bill(text) == expected


def test_the_bill_named_by_more_votes_solves_missing_short_and_mistyped_numbers():
    calls = pd.DataFrame(
        [
            (93, "HJR113", "TO AMEND H.J.RES. 1131 ON AID."),  # cut short
            (93, None, "TO PASS H.J.RES. 1131."),  # missing
            (93, "HJRES1131", "TO TABLE H.J.RES. 1311."),  # mistyped text
            (94, "HJRES1131", "TO TABLE H.J.RES. 1311."),  # each named by no other vote
            (94, "S5", "TO RECOMMIT THE BILL."),
            (94, None, "TO ADJOURN."),
        ],
        columns=["congress", "bill_number", "dtl_desc"],
    )
    long = ("hjres", 1131)
    assert st.early_bills(calls) == [long, long, long, ("hjres", 1311), ("s", 5), None]


@pytest.mark.parametrize(
    ("text", "has_bill", "expected"),
    [
        ("NOMINATION OF JOHN DOE TO BE JUDGE.  CONFIRMED.", False, "nomination"),
        ("TO AMEND S. 37 TO REQUIRE SENATE CONFIRMATION OF THE DIRECTOR.", True, "amendment"),
        ("TO TABLE DOLE AMENDMENT #10 TO THE PANAMA CANAL TREATY.", False, "treaty"),
        ("EXEC. N. 88TH CONG.  TOWER RESERVATION.", False, "treaty"),
        ("TO ADOPT ARTICLE I, IMPEACHMENT OF JUDGE CLAIBORNE.", False, "impeachment"),
        ("TO INSTRUCT THE SERGEANT AT ARMS TO REQUEST ATTENDANCE.", False, "attendance"),
        ("HR. 7885.  MANSFIELD MOTION TO ADJOURN.", True, "attendance"),
        ("TO INVOKE CLOTURE ON S. 5.", True, "cloture"),
        ("TO PASS S. 5, A BILL TO AMEND THE CLEAN AIR ACT.", True, "passage"),
        ("HR 3575.  PASSAGE.", True, "passage"),
        ("HR 7152.  ERVIN AMEND. TO STRIKE TITLE VII.", True, "amendment"),
        ("TO PROCEED TO CONSIDER S. 2851.", True, "procedural"),
    ],
)
def test_early_vote_types_come_from_the_text(text, has_bill, expected):
    assert st.early_type(text, has_bill) == expected


def test_early_nominations_and_trials_get_no_area_but_treaties_do(tmp_path, monkeypatch):
    for name, value in (("CONGRESSES", [99]), ("EARLY", [99]), ("STATUS", []), ("AGENDA", [99])):
        monkeypatch.setattr(st, name, value)
    texts = {
        1: ("S5", "TO PASS S. 5."),
        2: ("", "TO CONFIRM THE NOMINATION OF JOHN DOE."),
        3: ("", "TO RATIFY THE TREATY WITH CANADA."),
        4: ("", "TO AMEND H.R. 9 BY CUTTING FUNDS."),
        5: ("", "TO RECONSIDER THE LAST VOTE."),
    }
    header = "congress,rollnumber,date,session,clerk_rollnumber,yea_count,nay_count,bill_number"
    rows = [f'99,{n},1985-02-01,,,60,40,{b},,,"{t}"' for n, (b, t) in texts.items()]
    files = {
        "S099_rollcalls.csv": "\n".join([f"{header},vote_desc,vote_question,dtl_desc", *rows]),
        "cap_rollcalls.csv": "congress,chamber,rollnumber,bill_number ,pap_majortopic\n"
        + "\n".join(f"99,2,{n},{b},16" for n, (b, _) in texts.items()),
        "cap_bills.csv": "cong,bill_type,bill_no,description,pap_majortopic\n99,S,5,An act,8\n",
    }
    for name, text in files.items():
        (tmp_path / name).write_text(text)
    calls = st.build({name: tmp_path / name for name in files}).set_index("rollnumber")
    assert calls.vote_type.to_dict() == {
        1: "passage", 2: "nomination", 3: "treaty", 4: "amendment", 5: "procedural"
    }  # fmt: skip
    assert calls.bill.dropna().to_dict() == {1: "99-s-5", 4: "99-hr-9"}
    assert calls.policy_area.dropna().to_dict() == dict.fromkeys([1, 3, 4], "Defense")


def test_a_senator_with_a_high_code_counts_and_presidents_do_not(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "CONGRESSES", [84])
    path = tmp_path / "votes.csv"
    path.write_text(
        "congress,rollnumber,icpsr,cast_code\n84,1,99369,6\n84,1,5,1\n84,1,99899,1\n84,1,99901,6\n"
    )
    calls = pd.DataFrame({"congress": [84], "rollnumber": [1], "yea_count": [1], "nay_count": [1]})
    votes = st.member_votes({"S084_votes.csv": path}, calls)
    assert dict(zip(votes.icpsr, votes.vote, strict=True)) == {99369: -1, 5: 1}


def test_studies_get_one_vote_per_bill_and_never_the_closed_congresses(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "DATA_INTERIM", tmp_path)
    calls = [
        (88, 1, "1963-03-01", "88-s-1", "Defense", False),  # not contested
        (88, 2, "1963-03-02", "88-s-1", "Labor", True),
        (88, 3, "1963-03-03", "88-s-1", "Defense", True),  # a second one of the same bill
        (88, 4, "1963-03-04", None, "Defense", True),  # no bill
        (88, 5, "1963-03-05", "88-s-2", None, True),  # no area
        (89, 1, "1965-02-01", "89-s-1", "Defense", True),
    ]
    columns = ["congress", "rollnumber", "date", "bill", "policy_area", "contested"]
    pd.DataFrame(calls, columns=columns).to_parquet(tmp_path / "senate_topics.parquet")
    votes = [(c, n, who, v) for c, n, *_ in calls for who, v in ((99369, 1), (7, -1), (8, 0))]
    votes = pd.DataFrame(votes, columns=["congress", "rollnumber", "icpsr", "vote"])
    votes.loc[votes.congress.eq(89) & votes.icpsr.eq(99369), "icpsr"] = 9369  # changes party
    votes.to_parquet(tmp_path / "senate_votes.parquet")

    data = st.load_votes()
    assert set(zip(data.event, data.topic, data.year, strict=True)) == {
        (880002, "Labor", 1963),
        (890001, "Defense", 1965),
    }
    assert set(data.actor) == {9369, 7, 8}
    assert data[data.actor == 8].choice.isna().all()
    assert data[data.actor != 8].choice.isin([-1, 1]).all()
    assert set(st.load_votes(88, 88).congress) == {88}
    for first, last in ((79, 101), (101, 114), (78, 100)):
        with pytest.raises(ValueError, match="open"):
            st.load_votes(first, last)


def test_study_filters_both_parquet_reads_before_joining(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "DATA_INTERIM", tmp_path)
    calls = pd.DataFrame(
        [(c, 1, "1963-03-01", f"{c}-s-1", "Defense", True) for c in (87, 88, 89, 101)],
        columns=["congress", "rollnumber", "date", "bill", "policy_area", "contested"],
    )
    calls.to_parquet(tmp_path / "senate_topics.parquet")
    votes = calls[["congress", "rollnumber"]].assign(icpsr=7, vote=1)
    votes.to_parquet(tmp_path / "senate_votes.parquet")
    read = pd.read_parquet
    seen = {}

    def check(path, **kwargs):
        frame = read(path, **kwargs)
        seen[path.name] = set(frame.congress)
        return frame

    monkeypatch.setattr(pd, "read_parquet", check)
    with pytest.raises(ValueError, match="open"):
        st.load_votes(88, 101)
    assert not seen
    st.load_votes(88, 89)
    assert seen == {"senate_topics.parquet": {88, 89}, "senate_votes.parquet": {88, 89}}


def test_study_rejects_stale_or_incomplete_caches(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "DATA_INTERIM", tmp_path)
    calls = pd.DataFrame(
        [(88, i, "1963-03-01", f"88-s-{i}", "Defense", True) for i in (1, 2)],
        columns=["congress", "rollnumber", "date", "bill", "policy_area", "contested"],
    )
    calls.to_parquet(tmp_path / "senate_topics.parquet")
    with pytest.raises(ValueError, match="No roll calls"):
        st.load_votes(79, 87)
    calls.assign(contested=False).to_parquet(tmp_path / "senate_topics.parquet")
    with pytest.raises(ValueError, match="No contested bills"):
        st.load_votes(88, 88)
    calls.to_parquet(tmp_path / "senate_topics.parquet")
    votes = calls[["congress", "rollnumber"]].assign(icpsr=7, vote=1)
    for count in (0, 1):
        votes.iloc[:count].to_parquet(tmp_path / "senate_votes.parquet")
        with pytest.raises(ValueError, match="Missing member votes"):
            st.load_votes(88, 88)
