"""Link US Senate roll calls to their bill and policy area. Describes coverage, never positions."""

import argparse
import re
import time
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree

import pandas as pd
from signed_roles import sources
from signed_roles.paths import DATA_INTERIM, ROOT

CONGRESSES = range(101, 119)
STATUS = range(108, 119)  # GovInfo has no bill status files before the 108th
# The 118th is in the Policy Agendas file, but its topics sit next to other votes' numbers.
AGENDA = range(101, 118)
VOTEVIEW = "https://voteview.com/static/data/out"
AGENDAS = "https://minio.la.utexas.edu/compagendas"
GOVINFO = "https://www.govinfo.gov/bulkdata/BILLSTATUS"
BILL_TYPES = ("s", "hr", "sjres", "hjres", "sconres", "hconres", "sres")
AGENT = "research-data-client/1.0"
TOPICS = {
    1: "Macroeconomics",
    2: "Civil Rights",
    3: "Health",
    4: "Agriculture",
    5: "Labor",
    6: "Education",
    7: "Environment",
    8: "Energy",
    9: "Immigration",
    10: "Transportation",
    12: "Law and Crime",
    13: "Social Welfare",
    14: "Housing",
    15: "Domestic Commerce",
    16: "Defense",
    17: "Technology",
    18: "Foreign Trade",
    19: "International Affairs",
    20: "Government Operations",
    21: "Public Lands",
    23: "Culture",
}
# Only to check that two independent codings agree. Areas without a clear match are left out.
CRS_TO_AGENDA = {
    "Agriculture and Food": "Agriculture",
    "Armed Forces and National Security": "Defense",
    "Civil Rights and Liberties, Minority Issues": "Civil Rights",
    "Commerce": "Domestic Commerce",
    "Congress": "Government Operations",
    "Crime and Law Enforcement": "Law and Crime",
    "Economics and Public Finance": "Macroeconomics",
    "Education": "Education",
    "Energy": "Energy",
    "Environmental Protection": "Environment",
    "Finance and Financial Sector": "Domestic Commerce",
    "Foreign Trade and International Finance": "Foreign Trade",
    "Government Operations and Politics": "Government Operations",
    "Health": "Health",
    "Housing and Community Development": "Housing",
    "Immigration": "Immigration",
    "International Affairs": "International Affairs",
    "Labor and Employment": "Labor",
    "Public Lands and Natural Resources": "Public Lands",
    "Science, Technology, Communications": "Technology",
    "Social Welfare": "Social Welfare",
    "Taxation": "Macroeconomics",
    "Transportation and Public Works": "Transportation",
    "Water Resources Development": "Public Lands",
}
CONTESTED = 0.05
ENOUGH = 15
CLOTURE = {"On the Cloture Motion", "On Cloture on the Motion to Proceed"}
PASSAGE = {
    "On Passage of the Bill",
    "On the Joint Resolution",
    "On the Resolution",
    "On the Concurrent Resolution",
    "On the Conference Report",
    "On Overriding the Veto",
}
ATTENDANCE = {"On the Motion for Attendance", "On the Motion to Adjourn"}
AMENDMENT = {"On the Amendment", "Whether the Amendment is Germane"}
# Motions that dispose of an amendment or of the bill itself, depending on the text.
INDIRECT = {
    "On the Motion to Table",
    "On the Motion",
    "On the Point of Order",
    "On the Decision of the Chair",
    "On the Motion to Reconsider",
}
TITLE = re.compile(
    r"^an? (original |act|bill|joint |concurrent |executive |resolution)|^making |^providing for",
    re.IGNORECASE,
)
# Vote types that never receive a policy area.
NO_AREA = ["nomination", "impeachment", "attendance"]


def manifest():
    for congress in CONGRESSES:
        for kind in ("rollcalls", "votes"):
            name = f"S{congress}_{kind}.csv"
            yield f"{VOTEVIEW}/{kind}/{name}", name, "Voteview, Lewis et al. · https://voteview.com"
    note = "Policy Agendas Project · https://www.comparativeagendas.net/us"
    bills = "US-Legislative-congressional_bills_19.3_3_3%20%281%29.csv"
    yield f"{AGENDAS}/datasetfiles/{bills}", "cap_bills.csv", note
    yield f"{AGENDAS}/datasetfiles/rcv_voteview_v3_4.csv", "cap_rollcalls.csv", note
    yield f"{AGENDAS}/codebookfiles/Roll_Call_Codebook_v1.pdf", "cap_rollcalls_codebook.pdf", note
    for congress in STATUS:
        for kind in BILL_TYPES:
            name = f"BILLSTATUS-{congress}-{kind}.zip"
            yield f"{GOVINFO}/{congress}/{kind}/{name}", name, "US Government work, GovInfo"


def download():
    """Fetch every file once with four connections and a client name that says nothing of us."""
    sources.USER_AGENT = AGENT

    def get(item):
        url, name, note = item
        for attempt in range(3):
            try:
                return name, sources.fetch(url, "senate_topics", name, note)
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))

    with ThreadPoolExecutor(4) as pool:
        return dict(pool.map(get, manifest()))


def parse_bill(number):
    match = re.fullmatch(r"(S|HR|[HS]JRES|[HS]CONRES|[HS]RES)(\d+)", str(number))
    return (match[1].lower(), int(match[2])) if match else None


def same_title(description, titles):
    """The vote text repeats an official title, so it describes the bill and not an amendment."""

    def key(text):
        text = re.sub(r"^an? (original )?(bill|act) ", "", str(text).lower())
        return re.sub(r"\W+", "", text)[:60]

    return key(description) in {key(title) for title in titles}


def vote_type(question, number, description="", detail="", titles=()):
    question = re.sub(r"\s*\(.*", "", str(question))
    number = str(number)
    if question in ATTENDANCE:
        return "attendance"
    if number.startswith("PN") or question == "On the Nomination":
        return "nomination"
    # The Senate only votes on House simple resolutions when they carry articles of impeachment.
    if number.startswith("HRES") or question == "Guilty or Not Guilty":
        return "impeachment"
    if number.startswith("TREATY"):
        return "treaty"
    if question in CLOTURE:
        return "cloture"
    if question in AMENDMENT:
        return "amendment"
    if question in PASSAGE:
        return "passage"
    if question in INDIRECT:
        if re.search(r"\b(amendment|amdt\.?) no", str(detail), re.IGNORECASE):
            return "amendment"
        text = str(description or "")
        if text and not TITLE.match(text) and not same_title(text, titles):
            return "amendment"
    return "procedural"


def agenda_code(column):
    code = pd.to_numeric(column, errors="coerce")
    return code.where(code.isin(list(TOPICS)))


def unique_code(frame, keys):
    """One code per key; repeated rows that disagree are left blank."""
    groups = frame.groupby(keys).code
    return groups.first().where(groups.nunique() == 1)


def read_rollcalls(files):
    columns = ["congress", "rollnumber", "date", "session", "clerk_rollnumber", "yea_count",
               "nay_count", "bill_number", "vote_desc", "vote_question", "dtl_desc"]  # fmt: skip
    data = pd.concat(
        [pd.read_csv(files[f"S{c}_rollcalls.csv"], usecols=columns) for c in CONGRESSES],
        ignore_index=True,
    )
    if data.duplicated(["congress", "rollnumber"]).any():
        raise ValueError("Repeated roll call")
    return data


def read_agenda_votes(path, calls):
    """Topic of each vote. Rows whose bill number contradicts Voteview are discarded."""
    columns = ["congress", "chamber", "rollnumber", "bill_number", "pap_majortopic"]
    data = pd.read_csv(
        path, usecols=lambda c: c.strip() in columns, dtype=str, encoding_errors="replace"
    ).rename(columns=str.strip)
    data = data[data.chamber.isin(["2", "Senate"])]
    data = data.assign(
        congress=data.congress.astype(int),
        rollnumber=data.rollnumber.astype(int),
        code=agenda_code(data.pap_majortopic),
    )
    data = data[data.congress.isin(AGENDA)].merge(
        calls[["congress", "rollnumber", "bill_number"]],
        on=["congress", "rollnumber"],
        suffixes=("", "_voteview"),
    )
    # Some rows keep only the digits of the bill, so compare those.
    ours, theirs = (
        data[name].str.extract(r"(\d+)$", expand=False)
        for name in ("bill_number_voteview", "bill_number")
    )
    return unique_code(
        data[(ours == theirs) | ours.isna() | theirs.isna()], ["congress", "rollnumber"]
    )


def read_agenda_bills(path, needed):
    columns = ["cong", "bill_type", "bill_no", "description", "pap_majortopic"]
    parts = []
    for part in pd.read_csv(
        path, usecols=columns, dtype=str, encoding_errors="replace", chunksize=100_000
    ):
        part = part[pd.to_numeric(part.cong, errors="coerce") >= min(CONGRESSES)]
        keys = list(
            zip(part.cong.astype(int), part.bill_type.str.lower(), part.bill_no, strict=True)
        )
        part = part.assign(bill=["{}-{}-{}".format(*key) for key in keys])
        parts.append(part[part.bill.isin(needed)])
    data = pd.concat(parts)
    data["code"] = agenda_code(data.pap_majortopic)
    return pd.DataFrame(
        {"title": data.groupby("bill").description.first(), "code": unique_code(data, "bill")}
    )


def read_status(xml):
    """Policy area and titles in one GovInfo bill status file."""
    bill = ElementTree.fromstring(xml).find("bill")
    titles = {item.findtext("title") for item in bill.iterfind("titles/item")}
    return {
        "area": bill.findtext("policyArea/name"),
        "title": bill.findtext("title"),
        "titles": titles - {None},
    }


def senate_rolls(xml):
    """Senate roll calls that GovInfo lists for a bill, as (session, number)."""
    for vote in re.findall(rb"<recordedVote>(.*?)</recordedVote>", xml, re.DOTALL):
        session = re.search(rb"<sessionNumber>(\d+)<", vote)
        number = re.search(rb"<rollNumber>(\d+)<", vote)
        if b"<chamber>Senate<" in vote and session and number:
            yield int(session[1]), int(number[1])


def read_bill_status(files, needed):
    """Records of the bills that were voted, and the bills GovInfo gives for each roll call."""
    records, rolls = {}, defaultdict(set)
    for congress in STATUS:
        for kind in BILL_TYPES:
            with zipfile.ZipFile(files[f"BILLSTATUS-{congress}-{kind}.zip"]) as archive:
                for name in archive.namelist():
                    match = re.fullmatch(rf"BILLSTATUS-{congress}{kind}(\d+)\.xml", name)
                    if not match:
                        continue
                    xml = archive.read(name)
                    bill = f"{congress}-{kind}-{int(match[1])}"
                    if bill in needed:
                        records[bill] = read_status(xml)
                    for roll in senate_rolls(xml):
                        rolls[congress, *roll].add(bill)
    return records, rolls


def link_check(bill, listed):
    if not listed:
        return "not_listed"
    return "confirmed" if bill in listed else "other_bill"


def build(files):
    calls = read_rollcalls(files)
    parsed = calls.bill_number.map(parse_bill)
    calls["bill"] = [
        f"{congress}-{bill[0]}-{bill[1]}" if bill else None
        for congress, bill in zip(calls.congress, parsed, strict=True)
    ]
    needed = set(calls.bill.dropna())
    agenda = read_agenda_bills(files["cap_bills.csv"], needed)
    status, rolls = read_bill_status(files, needed)
    votes = read_agenda_votes(files["cap_rollcalls.csv"], calls)

    record = calls.bill.map(status)
    has = record.notna()
    calls["title"] = record[has].map(lambda r: r["title"])
    calls["title"] = calls.title.fillna(calls.bill.map(agenda.title))
    calls["bill_source"] = pd.Series("govinfo", index=calls.index).where(has)
    calls.loc[~has & calls.bill.isin(agenda.index), "bill_source"] = "cap_bills"
    calls["vote_type"] = [
        vote_type(
            row.vote_question,
            row.bill_number,
            "" if pd.isna(row.vote_desc) else row.vote_desc,
            row.dtl_desc,
            (found["titles"] if ok else set())
            | ({row.title} if isinstance(row.title, str) else set()),
        )
        for row, found, ok in zip(calls.itertuples(), record, has, strict=True)
    ]
    # Votes without a number are procedure, except amendments to the resolution of a treaty.
    allowed = ~calls.vote_type.isin(NO_AREA)
    allowed &= calls.bill.notna() | calls.vote_type.isin(["treaty", "amendment"])
    calls["legislative"] = calls.bill.notna() & ~calls.vote_type.isin(NO_AREA)
    # GovInfo lists the roll calls of each bill, which checks the number given by Voteview.
    calls["link_check"] = [
        link_check(bill, rolls.get(tuple(key), ())) if ok and key[0] in STATUS else None
        for bill, ok, *key in zip(
            calls.bill,
            calls.legislative,
            calls.congress,
            calls.session,
            calls.clerk_rollnumber,
            strict=True,
        )
    ]
    vote_code = pd.Series(
        votes.reindex(pd.MultiIndex.from_frame(calls[["congress", "rollnumber"]])).to_numpy(),
        index=calls.index,
    ).where(allowed)
    bill_code = calls.bill.map(agenda.code).where(allowed)
    calls["policy_area"] = vote_code.fillna(bill_code).map(TOPICS)
    calls["area_source"] = (
        pd.Series("cap_rollcalls", index=calls.index)
        .where(vote_code.notna(), "cap_bills")
        .where(calls.policy_area.notna())
    )
    calls["bill_policy_area"] = bill_code.map(TOPICS)
    calls["crs_policy_area"] = record[has].map(lambda r: r["area"])
    calls["crs_policy_area"] = calls.crs_policy_area.where(allowed)
    minority = calls[["yea_count", "nay_count"]].min(axis=1)
    total = calls.yea_count + calls.nay_count
    calls["contested"] = minority.ge(CONTESTED * total) & total.gt(0)
    calls["text"] = [
        " | ".join(dict.fromkeys(str(x).strip() for x in parts if isinstance(x, str) and x.strip()))
        for parts in zip(calls.vote_desc, calls.dtl_desc, calls.title, strict=True)
    ]
    return calls[
        ["congress", "rollnumber", "date", "session", "clerk_rollnumber", "vote_question",
         "vote_type", "bill_number", "bill", "bill_source", "link_check", "legislative",
         "policy_area", "area_source", "bill_policy_area", "crs_policy_area", "title", "text",
         "yea_count", "nay_count", "contested"]
    ]  # fmt: skip


def member_votes(files, calls):
    """+1 yea, −1 nay, 0 present, paired, announced or absent. Totals must equal the roll call."""
    parts = []
    for congress in CONGRESSES:
        data = pd.read_csv(
            files[f"S{congress}_votes.csv"],
            usecols=["congress", "rollnumber", "icpsr", "cast_code"],
        ).astype(int)
        # 999xx is the president's announced position; code 0 is a senator not in office.
        data = data[~data.icpsr.between(99900, 99999) & (data.cast_code > 0)]
        vote = data.cast_code.map({1: 1, 6: -1}).fillna(0).astype("int8")
        parts.append(data.assign(vote=vote).drop(columns="cast_code"))
    votes = pd.concat(parts, ignore_index=True)
    keys = ["congress", "rollnumber"]
    totals = calls.set_index(keys)[["yea_count", "nay_count"]]
    for value, name in ((1, "yea_count"), (-1, "nay_count")):
        found = votes[votes.vote == value].groupby(keys).size().reindex(totals.index, fill_value=0)
        if not found.eq(totals[name]).all():
            raise ValueError(f"Member votes do not add up to {name}")
    return votes


def enough(contested, column):
    """Areas with enough contested votes, and those where no single bill supplies over half."""
    counts = contested[column].value_counts()
    counts = counts[counts >= ENOUGH]
    top = (
        contested.fillna({"bill": "none"})
        .groupby(column)
        .bill.agg(lambda s: s.value_counts().max())
    )
    spread = [area for area in counts.index if not top[area] > counts[area] / 2]
    return counts, spread


def agreement(calls, reference):
    """Share of votes on the bill itself, not on amendments, where two codings coincide."""
    both = calls[calls.policy_area.notna() & reference.notna() & (calls.vote_type != "amendment")]
    return (both.policy_area == reference[both.index]).mean() if len(both) else None


def coverage(calls):
    rows = []
    for congress, group in calls.groupby("congress"):
        law = group[group.legislative]
        contested = group[group.contested]
        row = {
            "congress": congress,
            "first_vote": group.date.min(),
            "last_vote": group.date.max(),
            "roll_calls": len(group),
        }
        types = group.vote_type.value_counts()
        for name in ("amendment", "cloture", "passage", "procedural", "nomination", "treaty",
                     "impeachment", "attendance"):  # fmt: skip
            row[name] = types.get(name, 0)
        row |= {
            "with_bill": len(law),
            "share_with_bill": len(law) / len(group),
            "share_bill_record_found": law.bill_source.notna().mean(),
            "share_link_confirmed": (
                law.link_check.eq("confirmed").mean() if congress in STATUS else None
            ),
            "links_contradicted": (
                law.link_check.eq("other_bill").sum() if congress in STATUS else None
            ),
            "with_area": group.policy_area.notna().sum(),
            "share_with_area": group.policy_area.notna().mean(),
            "share_with_area_among_bills": law.policy_area.notna().mean(),
            "share_with_crs_among_bills": (
                law.crs_policy_area.notna().mean() if congress in STATUS else None
            ),
            "agrees_with_bill_code": agreement(law, law.bill_policy_area),
            "agrees_with_crs": agreement(law, law.crs_policy_area.map(CRS_TO_AGENDA)),
            "contested": len(contested),
            "contested_with_bill": contested.legislative.sum(),
            "contested_with_area": contested.policy_area.notna().sum(),
        }
        for prefix, column in (("areas", "policy_area"), ("crs_areas", "crs_policy_area")):
            counts, spread = enough(contested, column)
            row[f"{prefix}_15"] = len(counts)
            row[f"{prefix}_15_spread"] = len(spread)
            row[f"{prefix}_15_list"] = "; ".join(f"{a} {n}" for a, n in counts.items())
        by_area = contested.policy_area.value_counts()
        row |= {f"contested: {area}": by_area.get(area, 0) for area in TOPICS.values()}
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=int, default=0, help="print this many random links")
    parser.add_argument("--seed", type=int, default=33)
    args = parser.parse_args()
    files = download()
    calls = build(files)
    calls.to_parquet(DATA_INTERIM / "senate_topics.parquet", index=False)
    votes = member_votes(files, calls)
    votes.to_parquet(DATA_INTERIM / "senate_votes.parquet", index=False)
    table = coverage(calls)
    out = ROOT / "docs/research/senate-topics.csv"
    table.to_csv(out, index=False, float_format="%.4f")
    print(table.drop(columns=[c for c in table if "list" in c or ":" in c]).to_string(index=False))
    print(f"{len(calls)} roll calls, {len(votes)} member votes")
    linked = calls[
        calls.legislative & calls[["policy_area", "crs_policy_area"]].notna().any(axis=1)
    ]
    for row in linked.sample(args.sample, random_state=args.seed).itertuples():
        print(f"\n{row.congress}-{row.rollnumber} {row.bill_number} [{row.vote_question}]")
        print(f"  area={row.policy_area} | CRS={row.crs_policy_area}\n  {row.text[:600]}")


if __name__ == "__main__":
    main()
