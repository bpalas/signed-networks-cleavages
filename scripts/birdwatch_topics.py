"""Exploratory topic transfer from English Birdwatch note summaries."""

import pandas as pd

from scripts.birdwatch_transfer import read, run, source

TOPICS = {
    "pandemic": r"covid\w*|coronavirus|sars[- ]?cov\w*|pandemic|vaccin\w*|masks?|lockdowns?|pfizer|moderna",
    "elections": r"elections?|electoral|ballots?|vot(?:er|ers|ing)|recounts?|dominion",
    "policing": r"police|policing|cops?|sheriffs?|law enforcement|blm|black lives matter|george floyd|chauvin",
    "migration": r"immigra\w*|migrants?|asylum|refugees?|deport\w*|borders?",
    "guns": r"guns?|firearms?|rifles?|second amendment|2nd amendment|ar-15",
}


def label(notes):
    text = notes.summary.fillna("").str.lower().str.replace(r"https?://\S+", " ", regex=True)
    hits = pd.DataFrame({
        key: text.str.contains(rf"\b(?:{pattern})\b") for key, pattern in TOPICS.items()
    })
    unique = hits.groupby(notes.tweetId).transform("max").sum(axis=1).eq(1)
    return hits.idxmax(axis=1).where(unique & hits.any(axis=1))


def dataset():
    data = source()
    notes = read("notes", ["noteId", "tweetId", "summary"])
    notes = notes[notes.noteId.isin(data.noteId)].copy()
    notes["layer"] = label(notes)
    return data.drop(columns="layer").merge(notes[["noteId","layer"]].dropna(), on="noteId", validate="m:1")
