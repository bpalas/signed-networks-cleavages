"""Versioned public inputs for the text and signed-community benchmark."""

import re

import pandas as pd
from signed_roles.sources import fetch

from scripts.vote_replication import united_nations

EU = "https://github.com/HowTheyVote/data/releases/download/2026-12-19"
SPLITS = {"un": (2005, 2012), "ep": (2022, 2023)}


def un_title(desc):
    # Exclude agenda identifiers and trailing subject descriptors.
    if re.match(r"^A/\d+/", desc):
        fields = desc.split(" - ")
        if len(fields) < 2:
            return ""
        desc = fields[1]
    return re.split(r"\s*:\s*resolution\s*/", desc, flags=re.IGNORECASE)[0]


def un():
    data = united_nations(1980, 2019, whole=True)
    events = data.drop_duplicates("event").set_index("event")
    events = events.assign(text=events.descr.fillna("").map(un_title))
    choices = data.vote.map({"yes": 1, "no": -1, "abstain": 0})
    return events[["date", "text", "topic"]], data.assign(choice=choices)[
        ["event", "actor", "choice"]
    ]


def eu_path(name):
    file = f"{name}.csv.gz"
    return fetch(
        f"{EU}/{file}", "euro_parliament", file, "HowTheyVote.eu · https://howtheyvote.eu/about"
    )


def ep():
    a = pd.read_csv(eu_path("votes"))
    b = pd.read_csv(eu_path("oeil_subject_votes"), dtype={"oeil_subject_code": str})
    b["topic"] = b.oeil_subject_code.str.split(".").str[0]
    b = b[["vote_id", "topic"]].drop_duplicates()
    b = b[~b.vote_id.duplicated(keep=False)]
    a = a[
        a.timestamp.between("2019-07", "2024-06")
        & a.is_main
        & a.procedure_reference.notna()
        & a.procedure_title.notna()
    ]
    a = (
        a.merge(b, left_on="id", right_on="vote_id")
        .sort_values(["timestamp", "id"])
        .drop_duplicates("procedure_reference")
    )
    events = a.rename(
        columns={"vote_id": "event", "timestamp": "date", "procedure_title": "text"}
    ).set_index("event")
    chunks = pd.read_csv(
        eu_path("member_votes"), usecols=["vote_id", "member_id", "position"], chunksize=400000
    )
    v = pd.concat([c[c.vote_id.isin(events.index)] for c in chunks], ignore_index=True)
    v["choice"] = v.position.map({"FOR": 1, "AGAINST": -1, "ABSTENTION": 0})
    v = v.rename(columns={"vote_id": "event", "member_id": "actor"})
    return events[["date", "text", "topic"]], v[["event", "actor", "choice"]]


def dataset(name):
    events, votes = {"un": un, "ep": ep}[name]()
    events = events.sort_index().sort_values("date", kind="stable").copy()
    events["text"] = events.text.str.lower().str.replace(r"[\W\d_]+", " ", regex=True).str.strip()
    events = events[events.text.str.split().str.len() >= 3].drop_duplicates("text").copy()
    v, t = SPLITS[name]
    year = events.date.str[:4].astype(int)
    events["part"] = "train"
    events.loc[year >= v, "part"] = "validation"
    events.loc[year >= t, "part"] = "test"
    ballot = votes.pivot(index="event", columns="actor", values="choice").reindex(events.index)
    return events, ballot
