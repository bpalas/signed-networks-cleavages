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


def test_topics_of_another_bill_repeated_codes_and_the_118th_are_discarded(tmp_path):
    path = tmp_path / "votes.csv"
    path.write_text(
        "congress,chamber,rollnumber,bill_number ,pap_majortopic\n"
        "110,2,1,S5,8\n"  # same bill
        "110,2,2,HR9,3\n"  # another bill
        "110,2,3,5,8\n"  # digits only
        "110,2,4,S5,8\n110,2,4,S5,16\n"  # two topics
        "110,1,5,S5,8\n"  # House
        "118,Senate,1,S5,8\n"
    )
    calls = pd.DataFrame({"congress": [110] * 5 + [118], "rollnumber": [1, 2, 3, 4, 5, 1],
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
