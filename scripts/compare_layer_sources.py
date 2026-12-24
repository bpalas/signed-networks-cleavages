"""Compare open topics, a policy taxonomy and the dictionary as Chile v5 layers.

Relation signs are never loaded. Excerpts and labels stay in results/layer_sources.
Categories, hypotheses and the 0.5 cut were fixed before looking at any output.

    python -m scripts.compare_layer_sources label --size 12000
    python -m scripts.compare_layer_sources measure
"""

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.audit_edge_topics import find_runs, reference_labels
from scripts.chile_topics import PATTERNS

OUT = Path("results/layer_sources")
MODEL = "MoritzLaurer/bge-m3-zeroshot-v2.0"
SEED = 101
CUT = 0.5
LOCATED, UNIVERSE = 382996, 509461

# Major topics of the Comparative Agendas Project. Pensions are split from social
# welfare and the constitution from government operations, as Chile needs both.
POLICY = {
    "economia": "la economía, el presupuesto o los impuestos",
    "derechos": "derechos civiles, igualdad de género, aborto o derechos humanos",
    "salud": "la salud pública, los hospitales o la pandemia",
    "agricultura": "la agricultura o la pesca",
    "trabajo": "el trabajo, los salarios o los sindicatos",
    "educacion": "la educación, los colegios o las universidades",
    "ambiente": "el medio ambiente, el agua o la contaminación",
    "energia": "la energía, la electricidad o los combustibles",
    "migracion": "la migración o los extranjeros",
    "transporte": "el transporte público, las carreteras o el tránsito",
    "seguridad": "la delincuencia, la policía o la seguridad pública",
    "social": "las ayudas sociales, los bonos o la pobreza",
    "pensiones": "las pensiones, las AFP o el retiro de fondos previsionales",
    "vivienda": "la vivienda o el desarrollo urbano",
    "comercio": "las empresas, los bancos o el comercio interior",
    "defensa": "las fuerzas armadas o la defensa nacional",
    "tecnologia": "la ciencia, la tecnología o las telecomunicaciones",
    "comercio_exterior": "los tratados de libre comercio o las exportaciones",
    "exterior": "las relaciones exteriores o los conflictos con otros países",
    "constitucion": "la nueva constitución o el proceso constituyente",
    "estado": "la organización del Estado, los municipios o la descentralización",
    "recursos": "la minería, el litio, el cobre o los recursos naturales",
    "cultura": "la cultura, las artes o el deporte",
    "indigena": "los pueblos indígenas o el conflicto en La Araucanía",
}
# Interactions about politics itself, with no policy subject.
POLITICS = {
    "campana": "una campaña electoral, candidaturas o encuestas",
    "partidos": "la vida interna de los partidos o las coaliciones",
    "gabinete": "nombramientos, renuncias o cambios de gabinete",
    "escandalo": "un caso judicial, de corrupción o una acusación contra un político",
    "personal": "la vida personal, un homenaje o un funeral",
}

# EOM 100 groups whose terms name a policy subject, mapped from topics.csv alone.
# The rest are campaigns, parties, procedures, people or places.
OPEN_POLICY = {
    0: "pensiones/trabajo/economia",
    2: "seguridad/indigena",
    3: "salud",
    12: "exterior",
    16: "social/economia",
    18: "seguridad",
    19: "recursos",
    21: "exterior",
    24: "derechos/exterior",
    25: "derechos",
    26: "seguridad/derechos",
    27: "seguridad",
    30: "agricultura",
}
DICTIONARY = {
    **{k: k for k in PATTERNS},
    "tributacion": "economia",
    "genero": "derechos",
}


def panel():
    """Full masked EOM and leaf runs at minimum 100, on the same documents."""
    from signed_roles.builders.edge_topics import corpus

    from scripts.cluster_edges import chile, mask_roster

    runs = find_runs(Path("results/edge_topics"), 312752)
    folder, _ = runs[True, "eom", 100]
    docs, mapping = corpus(chile(), 0, seed=42)
    saved = pd.read_parquet(folder / "documents.parquet").sort_values("doc").reset_index(drop=True)
    if not np.array_equal(docs.article_id, saved.article_id):
        raise ValueError("Document order differs from the audited run")
    docs["open"] = saved.topic.to_numpy()
    docs["dictionary"] = reference_labels(mapping).to_numpy()
    sample = docs.sample(frac=1, random_state=SEED).index
    docs["order"] = -1
    docs.loc[sample, "order"] = np.arange(len(sample))
    docs["text"] = mask_roster(docs.text)
    return docs, mapping[["edge_row", "doc", "from_aid", "to_aid"]]


def label(size, batch):
    import torch
    from huggingface_hub import HfApi
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    docs, mapping = panel()
    mapping.to_parquet(OUT / "edges.parquet", index=False)
    docs.drop(columns="text").to_parquet(OUT / "documents.parquet", index=False)
    sample = docs[docs.order.between(0, size - 1)].sort_values("order")
    sample[["doc", "order", "text"]].to_parquet(OUT / "sample.parquet", index=False)
    revision = HfApi().model_info(MODEL).sha
    tok = AutoTokenizer.from_pretrained(MODEL, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL, revision=revision, dtype=torch.float16
    )
    model = model.to("cuda").eval()
    entail = {k.lower(): v for k, v in model.config.label2id.items()}["entailment"]
    names = {**POLICY, **POLITICS}
    hypotheses = [f"El asunto de este texto es {h}." for h in names.values()]
    texts = sample.text.tolist()
    lengths = np.argsort([len(t) for t in texts])[::-1]
    scores = np.zeros((len(texts), len(names)), dtype=np.float32)
    start = time.time()
    with torch.inference_mode():
        for step, i in enumerate(range(0, len(texts), batch)):
            ids = lengths[i : i + batch]
            left = [texts[j] for j in ids for _ in hypotheses]
            x = tok(
                left, hypotheses * len(ids), truncation="only_first", max_length=320,
                padding=True, return_tensors="pt",
            ).to("cuda")  # fmt: skip
            p = model(**x).logits.float().softmax(-1)[:, entail]
            scores[ids] = p.reshape(len(ids), -1).cpu().numpy()
            if step % 50 == 0:
                print(f"{i + len(ids)}/{len(texts)} in {time.time() - start:.0f}s", flush=True)
    table = pd.DataFrame(scores, columns=list(names))
    table.insert(0, "doc", sample.doc.to_numpy())
    table.to_parquet(OUT / "scores.parquet", index=False)
    meta = {"model": MODEL, "revision": revision, "size": size, "seconds": time.time() - start}
    (OUT / "label.json").write_text(json.dumps(meta, indent=1))


def taxonomy(scores, cut=CUT):
    """Highest-scoring category, 'unknown' below the cut."""
    values = scores[[*POLICY, *POLITICS]]
    return values.idxmax(axis=1).where(values.max(axis=1) >= cut, "unknown")


def groups(docs, edges, column, valid):
    """Reach and actor concentration of each layer. An actor counts once per excerpt."""
    ends = pd.concat([edges[["doc", k]].set_axis(["doc", "actor"], axis=1)
                      for k in ("from_aid", "to_aid")]).drop_duplicates()  # fmt: skip
    ends = ends.merge(docs[["doc", column, "period"]], on="doc")
    rows = []
    for name, g in ends[ends[column].isin(valid)].groupby(column):
        n = g.doc.nunique()
        blocks = ((g.period.str[:4].astype(int) - 2014) // 4).nunique()
        top, actors = g.actor.value_counts().max() / n, g.actor.nunique()
        rows.append({"layer": name, "documents": n, "actors": actors, "blocks": blocks,
                     "semesters": g.period.nunique(), "top_actor": top,
                     "passes": actors >= 30 and blocks == 3 and top <= 0.25})  # fmt: skip
    return pd.DataFrame(rows)


def measure(out):
    docs = pd.read_parquet(OUT / "documents.parquet")
    edges = pd.read_parquet(OUT / "edges.parquet")
    scores = pd.read_parquet(OUT / "scores.parquet")
    docs["period"] = docs.period.astype(str)
    part = docs.merge(
        pd.DataFrame({"doc": scores.doc, "taxonomy": taxonomy(scores)}), on="doc", validate="1:1"
    )
    linked = edges[edges.doc.isin(part.doc)]
    weight = part.doc.map(linked.doc.value_counts())
    docs["open_policy"], part["open_policy"] = docs.open, part.open
    sources = {
        "open": sorted(set(docs.open) - {-1}),
        "open_policy": list(OPEN_POLICY),
        "taxonomy": list(POLICY),
        "dictionary": list(PATTERNS),
    }
    layers, summary = [], []
    for scope, d, e in (("sample", part, linked), ("full", docs, edges)):
        for source, valid in sources.items():
            if source not in d:
                continue
            table = groups(d, e, source, valid)
            passing = table[table.passes].layer
            w = weight if scope == "sample" else d.doc.map(e.doc.value_counts())
            hit, good = d[source].isin(valid), d[source].isin(passing)
            located = LOCATED / UNIVERSE
            layers.append(table.assign(scope=scope, source=source))
            summary.append({
                "scope": scope, "source": source, "documents": len(d), "layers": len(table),
                "assigned_documents": hit.mean(),
                "assigned_relations": w[hit].sum() / w.sum() * located,
                "layers_passing": len(passing),
                "passing_documents": good.mean(),
                "passing_relations": w[good].sum() / w.sum() * located,
                "median_top_actor": table.top_actor.median(),
            })  # fmt: skip
    cuts = []
    for cut in (0.3, 0.5, 0.7, 0.9):
        t = taxonomy(scores, cut)
        cuts.append({"cut": cut, "policy": t.isin(POLICY).mean(),
                     "politics": t.isin(POLITICS).mean(),
                     "unassigned": t.eq("unknown").mean()})  # fmt: skip
    for name, frame in {
        "layer-sources": pd.DataFrame(summary),
        "layer-sources-groups": pd.concat(layers),
        "layer-sources-cuts": pd.DataFrame(cuts),
    }.items():
        frame.to_csv(out / f"{name}.csv", index=False, float_format="%.4f")
        print(frame.to_string(), "\n")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("label", "measure"))
    parser.add_argument("--size", type=int, default=12000)
    parser.add_argument("--batch", type=int, default=6)
    parser.add_argument("--out", type=Path, default=Path("docs/research"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.step == "label":
        label(args.size, args.batch)
    else:
        measure(args.out)
