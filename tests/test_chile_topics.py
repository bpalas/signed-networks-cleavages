import pandas as pd

from scripts.chile_topics import assign, classify, locate


def test_ambiguous_location_and_mixed_themes():
    assert locate("antes cita después", "cita", 3) == "es  …  de"
    assert locate("cita y cita", "cita") == ""
    assert locate("otro texto", "cita") == ""
    names = classify(pd.Series(["Pensiones y educación", "reforma tributaria", "partido"]))
    assert names.tolist() == ["mixed", "tributacion", "unknown"]


def test_headline_and_repeated_edges_do_not_change_local_topic():
    data = pd.DataFrame(
        {
            "article_id": [1, 1, 1, 2],
            "title": ["AFP"] * 4,
            "evidence_quote": ["la reforma", "la reforma", "pensiones", "educación"],
            "context": ["sobre salud", "sobre salud", "escuela y educación", ""],
        }
    )
    labeled = assign(data)
    assert labeled.local.tolist() == ["salud", "salud", "mixed"]
    assert labeled.source.tolist() == ["context", "context", "unresolved"]
