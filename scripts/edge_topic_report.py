"""Aggregate edge topic runs into comparison tables and figures (no article text)."""

import json

import numpy as np
import pandas as pd
from signed_roles import topic_metrics as tm


def load_runs(runs):
    rows = []
    for path in sorted(runs.glob("*/metrics.json")):
        rows.append(json.loads(path.read_text()))
    return pd.DataFrame(rows)


def masking(summary, runs, partner):
    """Agreement between visible and masked runs with the same stage, selection and minimum."""
    rows = []
    for _, run in summary[summary.config.isin(partner)].iterrows():
        other = summary[
            (summary.stage == run.stage)
            & (summary.config == partner[run.config])
            & (summary.minimum == run.minimum)
        ]
        if other.empty:
            continue
        a = pd.read_parquet(runs / run["name"] / "documents.parquet", columns=["doc", "topic"])
        b = pd.read_parquet(
            runs / other.iloc[0]["name"] / "documents.parquet", columns=["doc", "topic"]
        )
        both = a.merge(b, on="doc", suffixes=("_v", "_m"), validate="1:1")
        stats = tm.agreement(both.topic_v, both.topic_m)
        for name in (run["name"], other.iloc[0]["name"]):
            rows.append({"name": name, **{f"mask_{k}": v for k, v in stats.items()}})
    return pd.DataFrame(rows)


def performance(work):
    rows = []
    for path in sorted(work.glob("*/embedding-*.json")) + sorted(work.glob("*/umap-*.json")):
        data = json.loads(path.read_text())
        rows.append({"stage": path.parent.name, "step": path.stem, **data})
    return pd.DataFrame(rows)


def figures(summary, topics, coverage, folder):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder.mkdir(parents=True, exist_ok=True)
    colors = {"A": "#1b6ca8", "B": "#e07b39", "C": "#3a9e5f", "D": "#b8336a"}
    label = {
        "A": "A visibles · eom",
        "B": "B enmascarados · eom",
        "C": "C visibles · leaf",
        "D": "D enmascarados · leaf",
    }

    for stage, part in summary.groupby("stage"):
        part = part.sort_values(["minimum", "config"])
        fig, axes = plt.subplots(1, 4, figsize=(16, 3.8))
        metrics = [
            ("clusters", "Temas"),
            ("unassigned", "Documentos sin asignar"),
            ("share_sustantivo", "Asignados en temas sustantivos"),
            ("npmi_weighted", "Coherencia NPMI (ponderada)"),
        ]
        minima = sorted(part.minimum.unique())
        width = 0.8 / 4
        for ax, (key, title) in zip(axes, metrics, strict=True):
            for i, config in enumerate("ABCD"):
                rows = part[part.config == config].set_index("minimum").reindex(minima)
                ax.bar(
                    np.arange(len(minima)) + (i - 1.5) * width,
                    rows.get(key, np.nan),
                    width,
                    color=colors[config],
                    label=label[config],
                )
            ax.set_xticks(range(len(minima)), [f"min {m}" for m in minima])
            ax.set_title(title, fontsize=10)
            if key in ("unassigned", "share_sustantivo"):
                ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
            ax.spines[["top", "right"]].set_visible(False)
        axes[0].legend(fontsize=8, frameon=False)
        fig.suptitle(f"Etapa {stage}: comparación de configuraciones", fontsize=11)
        fig.tight_layout()
        fig.savefig(folder / f"{stage}_configs.png", dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    for _, row in summary.iterrows():
        marker = "o" if row.stage == "pilot" else "s"
        ax.scatter(
            row.unassigned,
            row.get("substantive_coverage", np.nan),
            s=30 + row.clusters,
            color=colors[row.config],
            marker=marker,
            alpha=0.8,
        )
        ax.annotate(
            f"{row.config}{row.minimum}{'' if row.stage == 'pilot' else '*'}",
            (row.unassigned, row.get("substantive_coverage", np.nan)),
            fontsize=7,
            xytext=(3, 3),
            textcoords="offset points",
        )
    ax.set_xlabel("Documentos sin asignar")
    ax.set_ylabel("Documentos en temas sustantivos (del total)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    ax.set_title(
        "Cobertura sustantiva frente a documentos omitidos\n(○ piloto, □ corpus completo *; tamaño = número de temas)",
        fontsize=9,
    )
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(folder / "coverage_tradeoff.png", dpi=150)
    plt.close(fig)

    composition = summary.set_index("name")[
        [c for c in summary.columns if c.startswith("share_") and c != "share_"]
    ].fillna(0)
    if not composition.empty:
        order = [
            "share_sustantivo",
            "share_generico",
            "share_persona",
            "share_partido",
            "share_medio_formula",
        ]
        composition = composition.reindex(columns=[c for c in order if c in composition])
        fig, ax = plt.subplots(figsize=(8, 0.35 * len(composition) + 1.5))
        left = np.zeros(len(composition))
        palette = ["#3a9e5f", "#9aa5ad", "#b8336a", "#1b6ca8", "#e0a339"]
        for column, color in zip(composition.columns, palette, strict=False):
            ax.barh(
                composition.index, composition[column], left=left, color=color, label=column[6:]
            )
            left += composition[column].to_numpy()
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
        ax.set_title(
            "Composición de los documentos asignados según lo que organiza cada tema", fontsize=10
        )
        ax.legend(
            fontsize=7, frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.08)
        )
        ax.invert_yaxis()
        ax.tick_params(axis="y", labelsize=7)
        fig.tight_layout()
        fig.savefig(folder / "topic_composition.png", dpi=150)
        plt.close(fig)

    for name in summary.loc[summary.stage == "full", "name"]:
        part = coverage[coverage.run == name]
        table = part.pivot_table(index="topic", columns="period", values="documents", fill_value=0)
        table = table.div(table.sum(1), axis=0)
        sizes = topics[topics.run == name].set_index("topic").documents
        table = table.loc[sizes.reindex(table.index).sort_values(ascending=False).index[:40]]
        fig, ax = plt.subplots(figsize=(10, 0.22 * len(table) + 1.6))
        ax.imshow(table.to_numpy(), aspect="auto", cmap="viridis")
        ax.set_yticks(range(len(table)), [str(t) for t in table.index], fontsize=6)
        ax.set_xticks(range(len(table.columns)), table.columns, rotation=90, fontsize=6)
        ax.set_title(f"{name}: distribución temporal de los 40 temas mayores", fontsize=9)
        fig.tight_layout()
        fig.savefig(folder / f"{name}_temporal.png", dpi=150)
        plt.close(fig)


def report(out, runs, work, configs, partner):
    summary = load_runs(runs)
    if summary.empty:
        raise SystemExit("No runs found")
    sensitivity = masking(summary, runs, partner)
    if not sensitivity.empty:
        summary = summary.merge(sensitivity, on="name", how="left")
    perf = performance(work)
    columns = [
        "name", "stage", "config", "variant", "selection", "minimum", "documents", "training",
        "edges", "clusters", "unassigned", "unassigned_edges", "size_min", "size_median",
        "size_max", "largest_share", "size_gini", "effective_topics", "npmi_mean",
        "npmi_weighted", "diversity", "cohesion_weighted", "centroid_similarity",
        "periods_total", "periods_present_median", "topics_all_periods_75",
        "peak_period_share_median", "actors_median", "pairs_median", "top_actor_share_median",
        "actor_jaccard_mean", "substantive_topics", "share_sustantivo", "share_generico",
        "share_persona", "share_partido", "share_medio_formula", "substantive_coverage",
        "mask_ari_all", "mask_nmi_all", "mask_ari_assigned", "mask_nmi_assigned",
        "mask_jointly_assigned", "mask_outlier_agreement", "cluster_seconds", "peak_rss_gb",
    ]  # fmt: skip
    summary = summary.reindex(columns=[c for c in columns if c in summary] + ["versions"])
    summary.sort_values(["stage", "config", "minimum"]).to_csv(
        out / "experiment_summary.csv", index=False
    )
    perf.to_csv(out / "performance.csv", index=False)

    topics, coverage, overlap = [], [], []
    for name in summary.name:
        folder = runs / name
        t = pd.read_csv(folder / "topic_metrics.csv")
        topics.append(t.assign(run=name))
        edges = pd.read_parquet(folder / "edge_topics.parquet", columns=["period", "topic", "doc"])
        cov = (
            edges.groupby(["topic", "period"])
            .agg(edges=("doc", "size"), documents=("doc", "nunique"))
            .reset_index()
        )
        coverage.append(cov.assign(run=name))
        o = pd.read_csv(folder / "actor_overlap.csv")
        overlap.append(o.assign(run=name))
    topics = pd.concat(topics)
    topics = topics[["run"] + [c for c in topics.columns if c != "run"]]
    topics.to_csv(out / "topics.csv", index=False, encoding="utf-8-sig")
    coverage = pd.concat(coverage)[["run", "topic", "period", "documents", "edges"]]
    coverage.to_csv(out / "topic_coverage.csv", index=False)
    overlap = pd.concat(overlap)
    overlap[["run"] + [c for c in overlap.columns if c != "run"]].to_csv(
        out / "actor_overlap.csv", index=False
    )

    stage = "full" if (summary.stage == "full").any() else "pilot"
    chosen = summary[summary.stage == stage].name.tolist()
    base = pd.read_parquet(work / stage / "mapping.parquet")
    for name in chosen:
        part = pd.read_parquet(
            runs / name / "edge_topics.parquet", columns=["edge_row", "topic", "strength"]
        )
        part = part.rename(columns={"topic": f"topic_{name}", "strength": f"strength_{name}"})
        base = base.merge(part, on="edge_row", validate="1:1")
    base.sort_values("edge_row").to_parquet(out / "edge_topics.parquet", index=False)

    figures(summary, topics, coverage, out / "figures")
    print(f"{len(summary)} runs aggregated in {out}")
