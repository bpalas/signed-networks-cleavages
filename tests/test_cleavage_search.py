import importlib.util
from pathlib import Path

import pandas as pd

spec = importlib.util.spec_from_file_location(
    "cleavage_search", Path(__file__).resolve().parents[1] / "scripts" / "cleavage_search.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)


def row(network_id, free=0.9, l1=(2.0, 1.0, 0.1), bal=(0.8, 0.1, 0.05), cov=0.6, fr=(0.1, 0.3, 0.02), t=0):
    return {"network_id": network_id, "t": t, "n": 100, "null_free_edges": free,
            "lambda1_obs": l1[0], "lambda1_null_mean": l1[1], "lambda1_null_sd": l1[2],
            "balance_obs": bal[0], "balance_null_mean": bal[1], "balance_null_sd": bal[2],
            "coverage_obs": cov, "frustration_obs": fr[0], "frustration_null_mean": fr[1],
            "frustration_null_sd": fr[2], "domain": "test"}


def levels(rows):
    return list(search.evaluate(pd.DataFrame(rows))["level"])


def test_levels_follow_clauses():
    rows = [
        row("strong"),
        row("elite", cov=0.1),
        row("minority", bal=(0.1, 0.02, 0.01), fr=(0.29, 0.3, 0.02)),
        row("none", l1=(1.0, 1.0, 0.1), bal=(0.1, 0.1, 0.05), fr=(0.3, 0.3, 0.02)),
        row("no_power", free=0.2),
    ]
    assert levels(rows) == ["fuerte", "debil", "eje sin bandos", "sin clivaje", "indeterminado"]


def test_index_is_zero_when_frustration_exceeds_null():
    df = search.evaluate(pd.DataFrame([row("x", fr=(0.4, 0.3, 0.02))]))
    assert df["index"].iloc[0] == 0


def test_summary_ignores_indeterminate_periods_and_flags_invalid_domains():
    rows = [row("a", t=0), row("a", t=1), row("a", t=2, free=0.1), row("b")]
    rows[-1]["domain"] = "finance"
    ranking = search.summarize(search.evaluate(pd.DataFrame(rows)))
    a = ranking.set_index("network_id").loc["a"]
    assert a["level"] == "fuerte" and a["informative"] == 2
    assert ranking["network_id"].iloc[-1] == "b"
