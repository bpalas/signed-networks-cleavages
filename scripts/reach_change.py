"""When does the DerStandard division change, and is it always the same one? Added to experiment 09.

Same design as `reach_years`: half of the people are well known, only a few relations are seen of
the others, and the forecast is about them, in pairs without common neighbours.

- month: the other topics of a month predict the topic left out in that same month. Each month is
  measured on its own, so a change can be dated. The best single step is fitted before and after 2018.
  The panel changes every month. Around each step it is repeated with the same people for two years.
- people: the same thousand people in every half-year, so nobody enters or leaves. What was learnt
  in each half-year predicts the next one, and what was learnt in 2018 predicts all of them.
- axis: the division of every half-year against the one of 2018, for those same people.
- never met: nothing is hidden. Three thousand people, and only the pairs without a single common
  vote in a half-year, on any article. They do have common neighbours. What was learnt from
  everybody else predicts them in the next half-year.

`division` is the axis after taking out the individual tendencies. Before the change the axis of
the whole matrix is partly made of people who disagree with everybody.

    python -m scripts.reach_change
"""

import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from itertools import combinations

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_INTERIM

from scripts import layer_bench as bench
from scripts import reach, reach_core
from scripts.derstandard_01c_data import TOPICS, read

FOLDER = DATA_INTERIM / "derstandard/01c"
PEOPLE = 1000
MORE = 3000  # with fewer people almost every pair has met
LEVELS = (0.25, 1)
DRAWS = 3  # cores, equal in every half-year
MODELS = ("axis", "division", "tendency")
HALVES = range(0, 120, 6)
YEAR_2018 = 60  # first half
RANGES = {"rise": (12, 60), "fall": (60, 108)}  # 2014 to 2017 and 2018 to 2021
AROUND = {"rise": (20, 44), "fall": (69, 93)}  # a year on each side of the steps found
STEADY = ", same people"


def month_name(m):
    return f"{2013 + m // 12}-{m % 12 + 1:02d}"


def half_name(m):
    return f"{2013 + m // 12}S{m % 12 // 6 + 1}"


# ---------------------------------------------------------------- votes


def fresh(m, start):
    """Comments of a month on articles of the six topics that were opened since `start`."""
    return (read(FOLDER, m, "first") >= start) & (read(FOLDER, m, "topic") >= 0)


def activity(months):
    total = np.zeros(0, int)
    for m in months:
        size = np.diff(read(FOLDER, m, "offset"))
        count = np.bincount(read(FOLDER, m, "voter")[np.repeat(fresh(m, months[0]), size)])
        total = np.pad(total, (0, max(0, len(count) - len(total))))
        total[: len(count)] += count
    return total


def most_active(count, size=PEOPLE):
    return np.sort(np.argsort(-count, kind="stable")[:size])


def covotes(months, panel):
    """Signed and total common votes of every pair, by topic."""
    signed, count = np.zeros((2, len(TOPICS), len(panel), len(panel)), np.float32)
    for m in months:
        size = np.diff(read(FOLDER, m, "offset"))
        voter = read(FOLDER, m, "voter")
        ok = np.isin(voter, panel) & np.repeat(fresh(m, months[0]), size)
        comment = np.repeat(np.arange(len(size)), size)[ok]
        topic, sign = read(FOLDER, m, "topic")[comment], read(FOLDER, m, "sign")[ok]
        for k in range(len(TOPICS)):
            at = topic == k
            votes = bench.Votes(comment[at], voter[ok][at], sign[at], comment[at])
            both = reach.covotes(votes, panel)
            signed[k] += both[0]
            count[k] += both[1]
    return signed, count


def ever_met(months, panel):
    """Pairs with a common vote on any article, also the old ones and those without a topic."""
    met = np.zeros((len(panel), len(panel)), bool)
    for m in months:
        size, voter = np.diff(read(FOLDER, m, "offset")), read(FOLDER, m, "voter")
        ok = np.isin(voter, panel)
        comment = np.repeat(np.arange(len(size)), size)[ok]
        votes = bench.Votes(comment, voter[ok], read(FOLDER, m, "sign")[ok], comment)
        met |= reach.covotes(votes, panel)[1] > 0
    return met


# ---------------------------------------------------------------- scores


def relations(signed, count):
    """Mean agreement of every pair that met, centred, and a mask of those pairs."""
    seen = (count > 0).astype(np.float32)
    mean = np.divide(signed, count, out=np.zeros_like(signed), where=count > 0)
    return mean - mean.sum() / seen.sum() * seen, seen


def without_tendency(s, seen):
    """Relations after taking out the best sum of two individual tendencies."""
    known = seen.sum(axis=0)
    own = np.linalg.solve(seen + np.diag(known + 1), s.sum(axis=0))
    return (s - (own[:, None] + own) * seen).astype(np.float32)


def scores(s, seen):
    rate = s.sum(axis=0) / np.maximum(seen.sum(axis=0), 1)
    division = bench.spectral(without_tendency(s, seen))
    return {
        "axis": bench.spectral(s),
        "division": division,
        "tendency": rate[:, None] + rate,
    }


def cell(signed, count, core, level, tests, noise, seed):
    """Forecast of several tests from what is known of the core and a glimpse of the others."""
    rng = np.random.default_rng([*seed, int(100 * level)])
    s, seen = reach_core.observe(signed, count, core, round(np.sqrt(level * core.sum())), rng)
    common, active = seen @ seen, ~core & (seen.sum(axis=0) > 0)
    found, zero = scores(s, seen), np.zeros_like(seen)
    rows = []
    for name, y in tests.items():
        # Pairs with common neighbours count as already met, so only strangers are left.
        out = reach.evaluate(found, common > 0, zero, active, y, noise, rng)
        rows += [(name, *r[1:], b) for r, b in zip(*out[:2], strict=True)]
    return rows


# ---------------------------------------------------------------- the three readings


def month(m, panel=None):
    part = "month" if panel is None else "month" + STEADY
    panel = most_active(activity([m])) if panel is None else panel
    signed, count = covotes([m], panel)
    noise, rows = reach.weights(panel), []
    core = np.random.default_rng([41, m]).permutation(len(panel)) < len(panel) // 2
    for k, topic in enumerate(TOPICS):
        rest = [i for i in range(len(TOPICS)) if i != k]
        for level in LEVELS:
            tests = {month_name(m): np.sign(signed[k])}
            train = signed[rest].sum(axis=0), count[rest].sum(axis=0)
            found = cell(*train, core, level, tests, noise, [42, m, k])
            rows += [(part, month_name(m), topic, level, 0, *r) for r in found]
    return rows


def same_people(spans):
    """The thousand people with most votes in their least active span of months."""
    with ProcessPoolExecutor(4) as pool:
        counts = list(pool.map(activity, spans))
    size = min(map(len, counts))  # codes grow with time, so newcomers are not in every span
    least = np.min([c[:size] for c in counts], axis=0)
    panel = most_active(least)
    return panel, int(least[panel].min())


def forecasts(half, votes, noise, cores):
    """What was learnt in a half-year against the next one. The one of 2018, against all of them."""
    signed, count = votes[half]
    later = [h for h in HALVES if h == half + 6 or half == YEAR_2018]
    if not later:
        return []
    rows = []
    for k, topic in enumerate(TOPICS):
        rest = [i for i in range(len(TOPICS)) if i != k]
        train = signed[rest].sum(axis=0), count[rest].sum(axis=0)
        tests = {half_name(h): np.sign(votes[h][0][k]) for h in later}
        for draw, core in enumerate(cores):
            for level in LEVELS:
                found = cell(*train, core, level, tests, noise, [43, half, k, draw])
                rows += [("people", half_name(half), topic, level, draw, *r) for r in found]
    return rows


def never_met(half):
    """Real strangers of a half-year against the next one. Every known vote is used."""
    panel = most_active(activity(range(half, half + 6)), MORE)
    signed, count = covotes(range(half, half + 6), panel)
    test = np.sign(covotes(range(half + 6, half + 12), panel)[0])
    met = ever_met(range(half, half + 6), panel)
    noise, rows = reach.weights(panel), []
    for k, topic in enumerate(TOPICS):
        rest = [i for i in range(len(TOPICS)) if i != k]
        s, seen = relations(signed[rest].sum(axis=0), count[rest].sum(axis=0))
        rng, active = np.random.default_rng([45, half, k]), seen.any(axis=0)
        out = reach.evaluate(scores(s, seen), met, np.zeros_like(seen), active, test[k], noise, rng)
        name = ("never met", half_name(half), topic, 0, 0, half_name(half + 6))
        rows += [(*name, *r[1:], b) for r, b in zip(*out[:2], strict=True)]
    return rows


def sides(signed, count):
    """Position of every person in the division, one unit of evidence per pair."""
    s = without_tendency(*relations(signed, count))
    degree = np.abs(s).sum(axis=0)
    d = 1 / np.sqrt(degree + degree.mean())
    values, vectors = bench.eigsh(s * d[:, None] * d, k=2, which="LA", v0=np.ones(len(s)))
    order = np.argsort(-values)
    return vectors[:, order[0]], values[order]


def likeness(a, b):
    return abs(np.corrcoef(a, b)[0, 1])


def whole(half):
    """Reliability of six topics from the likeness of two halves of three (Spearman-Brown)."""
    return 2 * half / (1 + half)


def division(votes):
    """Is it the division of 2018, is it the same in different topics, and does a second one grow?

    A weak division is also measured with more noise, and noise alone makes two axes differ. So the
    likeness to 2018 is compared with the one expected if both were the same division.
    """
    six = range(len(TOPICS))
    trios = [c for c in combinations(six, 3) if 0 in c]  # ten ways to divide the topics in two

    def position(half, topics):
        return sides(*(x[list(topics)].sum(axis=0) for x in votes[half]))

    def between_topics(half):
        pairs = [(position(half, c)[0], position(half, set(six) - set(c))[0]) for c in trios]
        return np.mean([likeness(*p) for p in pairs])

    reference, own = position(YEAR_2018, six)[0], between_topics(YEAR_2018)
    for half in votes:
        now, values = position(half, six)
        same = between_topics(half)
        row = {"part": "axis", "train": half_name(half)}
        yield row | {"what": "like 2018", "value": likeness(now, reference)}
        yield row | {"what": "like 2018 if the same", "value": np.sqrt(whole(same) * whole(own))}
        yield row | {"what": "like itself in other topics", "value": same}
        yield row | {"what": "second over first", "value": values[1] / values[0]}
        count = votes[half][1]
        pairs = len(now) * (len(now) - 1)
        yield row | {"what": "common votes of a pair", "value": count.sum() / pairs}


# ---------------------------------------------------------------- report

COLUMNS = ["part", "train", "topic", "level", "draw", "test", "what", "agree", "conflict", "auc"]


def table(rows):
    d = pd.DataFrame(rows, columns=[*COLUMNS, "draws"])
    d["weight"] = reach.balance(d.agree, d.conflict)
    out, by = [], ["part", "train", "test", "what"]
    for key, g in d.groupby(by, sort=False):
        low, high = np.quantile(reach.pooled(np.stack(g.draws)), [0.025, 0.975])
        row = {"value": np.average(g.auc, weights=g.weight), "low": low, "high": high}
        row["pairs"] = int((g.agree + g.conflict).sum())
        out.append(dict(zip(by, key, strict=True)) | row)
    return pd.DataFrame(out), d


def step(y, edge=6):
    """Best split of a series in two levels: where it is and how much the level changes."""

    def cost(k):
        return np.var(y[:k]) * k + np.var(y[k:]) * (len(y) - k)

    k = min(range(edge, len(y) - edge + 1), key=cost)
    return k, y[k:].mean() - y[:k].mean()


def monthly(d, what, months, part="month"):
    """AUC and weight by month and topic. The first column is the estimate and the others, draws."""
    auc, weight = np.zeros((2, len(months), len(TOPICS), 1 + reach.REPS))
    names = [month_name(m) for m in months]
    d = d[(d.part == part) & (d.what == what) & d.train.isin(names)]
    for (name, topic), g in d.groupby(["train", "topic"]):
        at, draws = (names.index(name), TOPICS.index(topic)), np.stack(g.draws)
        auc[at] = np.r_[np.average(g.auc, weights=g.weight), reach.pooled(draws)]
        weight[at] = np.r_[g.weight.sum(), draws[:, 1].sum(axis=0)]
    return auc, weight


def dates(d, rng, ranges, panel=""):
    """Month of the step in each range, resampling people and topics together."""
    six = np.arange(len(TOPICS))
    for part, limits in ranges.items():
        names = [month_name(m) for m in range(*limits)]
        for what in ("axis", "division"):
            auc, weight = monthly(d, what, range(*limits), "month" + panel)

            def series(topics, draw, auc=auc, weight=weight):
                w = weight[:, topics, draw]
                return (auc[:, topics, draw] * w).sum(axis=1) / w.sum(axis=1)

            k, size = step(series(six, 0))
            many = [step(series(rng.choice(six, len(six)), 1 + r)) for r in range(reach.REPS)]
            when = pd.Series([names[m[0]] for m in many])
            low, high = np.quantile([m[1] for m in many], [0.025, 0.975])
            first, last = when.sort_values().iloc[[4, -5]]
            row = {"part": part + panel, "what": what, "value": size, "low": low, "high": high}
            yield row | {"train": names[k], "first": first, "last": last}


def main():
    began = time.time()
    with ProcessPoolExecutor(4) as pool:
        rows = [r for part in pool.map(month, range(120)) for r in part]
    for limits in AROUND.values():
        panel, least = same_people([[m] for m in range(*limits)])
        print(f"at least {least} votes per month from {month_name(limits[0])}", flush=True)
        with ProcessPoolExecutor(4) as pool:
            found = pool.map(month, range(*limits), [panel] * (limits[1] - limits[0]))
            rows += [r for part in found for r in part]
    with ProcessPoolExecutor(2) as pool:  # about 1.5 GB each
        rows += [r for part in pool.map(never_met, HALVES[:-1]) for r in part]
    panel, least = same_people([range(h, h + 6) for h in HALVES])
    print(f"at least {least} votes per half-year, {time.time() - began:.0f} s", flush=True)
    with ProcessPoolExecutor(4) as pool:
        found = pool.map(covotes, [range(h, h + 6) for h in HALVES], [panel] * len(HALVES))
        votes = dict(zip(HALVES, found, strict=True))
    noise, order = reach.weights(panel), np.random.default_rng(44)
    cores = [order.permutation(PEOPLE) < PEOPLE // 2 for _ in range(DRAWS)]
    with ThreadPoolExecutor(4) as pool:
        parts = pool.map(lambda h: forecasts(h, votes, noise, cores), HALVES)
        rows += [r for part in parts for r in part]
    out, cells = table(rows)
    rng = np.random.default_rng(0)
    steps = [*dates(cells, rng, RANGES), *dates(cells, rng, AROUND, STEADY)]
    out = pd.concat([out, pd.DataFrame(steps)])
    out = pd.concat([out, pd.DataFrame(division(votes))])
    out.to_csv(reach.OUT / "change.csv", index=False, float_format="%.4f")
    print(out[~out.part.str.startswith("month")].round(3).to_string(index=False))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
