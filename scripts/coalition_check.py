"""Additional judicial holdout and descriptive continuity of estimated camps."""

from itertools import combinations

import numpy as np
import pandas as pd

from scripts.margin_transfer import assess, predict
from scripts.un_transfer import blocks, fit, holm, sensitivities
from scripts.vote_replication import panels, supreme_court, united_nations

TOPICS = ("civil_rights", "criminal", "economic", "federalism", "first_amendment", "judicial")


def holdout():
    data = supreme_court(2010, 2014, 2012)
    data = data[data.topic.isin(TOPICS)]
    actors = sorted(data.actor.unique())
    assert len(actors) == 9 and data.groupby("event").topic.nunique().max() == 1

    def table(period, topic):
        x = data[(data.period == period) & (data.topic == topic)]
        return (
            x.pivot(index="actor", columns="event", values="choice").reindex(actors).to_numpy(float)
        )

    partitions = np.ones((126, 9))
    for k, group in enumerate(combinations(range(9), 4)):
        partitions[k, list(group)] = -1
    forecasts = []
    alternatives = []
    rows = []
    for i, target in enumerate(TOPICS):
        pred = predict([table(0, t) for t in TOPICS if t != target])
        row = next(assess("SCOTUS", 2012, target, [pred], table(1, target), 71000 + i))
        row["method"] = "lagged"
        match = np.flatnonzero(abs(partitions @ pred) == 9)
        if len(match) != 1:
            raise ValueError("Expected a four versus five partition")
        forecasts.append(match[0])
        a, b, _ = sensitivities(partitions, table(1, target))
        scores = ((a + b) / 2).mean(axis=1)
        alternatives.append(scores)
        row["rank_or_tied"] = int((scores >= row["score"] - 1e-12).sum())
        rows.append(row)
    frame = pd.DataFrame(rows)
    frame["holm"] = holm(frame.p.fillna(1))
    frame["distinct_partitions"] = len(set(forecasts))
    if len(set(forecasts)) == 1:
        frame["macro_rank_or_tied"] = int(
            (np.mean(alternatives, axis=0) >= frame.score.mean() - 1e-12).sum()
        )
    return frame


def continuity(source, topic, year, x, y):
    common = pd.concat([x, y], axis=1, join="inner")
    a, b = common.to_numpy().T
    return {
        "source": source,
        "topic": topic,
        "year": year,
        "common": len(a),
        "agreement": (1 + abs(np.mean(a * b))) / 2,
        "abs_correlation": abs(np.corrcoef(a, b)[0, 1]) if a.std() * b.std() > 0 else np.nan,
    }


def transitions():
    data = blocks(united_nations(1990, 2019, whole=True))
    topics = sorted({t for _, t in data})
    for topic in topics:
        previous = None
        for year in range(1995, 2020, 5):
            actors, now, _, _ = fit(data, year, [t for t in topics if t != topic])
            current = pd.Series(now[0], index=actors)
            if previous is not None:
                yield continuity("UN", topic, year, previous, current)
            previous = current
    topics, layers, _ = panels(supreme_court())
    for i, topic in enumerate(topics):
        sides = [
            pd.Series(predict([pair[t] for j, pair in enumerate(layers) if j != i]))
            for t in range(2)
        ]
        yield continuity("SCOTUS", topic, 2000, *sides)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transitions", action="store_true")
    data = pd.DataFrame(transitions()) if parser.parse_args().transitions else holdout()
    print(data.to_csv(index=False, float_format="%.8f"), end="")
