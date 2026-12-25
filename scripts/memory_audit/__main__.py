"""Reproduce the six public Chile cells and their aggregate diagnostics."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.un_transfer import holm

from . import OUT, THESIS, TWO, WINDOWS, ba, candidates, fit, load, predict, training
from .margins import conditional, exact, movable
from .resampling import draws, evaluate, intervals, joint


def summarize(test, labels):
    y, pred = test.sign.to_numpy(), test["axis"].to_numpy()
    bloc = labels[test.i] * labels[test.j]
    ok = np.isfinite(bloc)
    return {
        "actors": len(np.union1d(test.i, test.j)),
        "accuracy": (pred == y).mean(),
        "always_negative": (y < 0).mean(),
        "ppv": (y[pred > 0] > 0).mean(),
        "npv": (y[pred < 0] < 0).mean(),
        "labeled": ok.sum(),
        "axis_labeled": ba(pred[ok], y[ok]),
        "bloc": ba(bloc[ok], y[ok]),
    }


def audit(df, labels):
    main, neighbors, controls, mobility = [], [], [], []
    cells = {}
    for start, end in WINDOWS:
        panel, g = fit(training(df, start), len(labels))
        permutations = draws(panel, [312, start, len(TWO), 0])
        if end - start == 4:
            by_neighbor = draws(panel, [2026, start])
        for t, topic in enumerate(TWO):
            key = {"start": start, "end": end, "topic": topic}
            new, total = candidates(df, end, topic)
            test = predict(new, panel, g)
            cells[start, end, topic] = test
            main.append(
                {
                    **key,
                    "total": total,
                    "candidates": len(new),
                    "panel": len(panel),
                    **evaluate(test, panel, permutations),
                    **summarize(test, labels),
                    **intervals(test, [start, end, t, 76]),
                }
            )
            if end - start == 4:
                for group, keep in [("no_common", ~test.common), ("common", test.common)]:
                    sub = test[keep]
                    neighbors.append(
                        {
                            **key,
                            "group": group,
                            **evaluate(sub, panel, by_neighbor),
                            **intervals(sub, [713, start, t]),
                        }
                    )
            args = tuple(test[name].to_numpy() for name in ["i", "j", "sign", "axis"])
            mask = movable(*args[:3])
            mobility.append(
                {**key, "pairs": len(test), "can_flip": mask.sum(), **exact(*args, mask)}
            )
            for r in [2, 4]:
                controls.append(
                    {
                        **key,
                        "n": len(test),
                        "score": main[-1]["axis"],
                        **conditional(*args, seed=[start, end, t, r], sweeps=r),
                    }
                )

    chile = pd.DataFrame(main)
    chile["holm6"] = holm(chile.p.to_numpy())
    vecinos = pd.DataFrame(neighbors)
    vecinos["holm8"] = holm(vecinos.p.to_numpy())
    control = pd.DataFrame(controls)
    control["holm6"] = control.groupby("sweeps").p.transform(lambda p: holm(p.to_numpy()))
    return {
        "chile": chile,
        "conjunto": joint(cells),
        "vecinos": vecinos,
        "controles": control,
        "movilidad": pd.DataFrame(mobility),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--thesis", type=Path, default=THESIS)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    results = audit(*load(args.thesis))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, frame in results.items():
        frame.to_csv(args.output / f"{name}.csv", index=False, float_format="%.6f")
    n = results["vecinos"].groupby("group").pairs.sum()
    print(f"Common neighbors in training: {n.common}/{n.sum()} ({n.common / n.sum():.1%})")
    print(results["conjunto"].query("selection == 'adjacent'").to_string(index=False))


if __name__ == "__main__":
    main()
