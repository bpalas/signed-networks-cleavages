"""Policy layers for Chile v5, adopted as the main source of topics (A9).

A layer takes the highest score among its hypotheses. An excerpt gets the best
category overall if it reaches CUT, so a politics category can win and leave it
without a layer. Changing anything below requires a new VERSION.
"""

import hashlib
import json

import numpy as np
import pandas as pd

from scripts.compare_layer_sources import MODEL, OUT, POLICY, POLITICS

VERSION = "chile-policy-v1"
REVISION = "9abf1c8aaeb82a2447809c20753ed0b106b76652"
CUTS = (0.5, 0.7, 0.8, 0.9)
CUT = 0.7  # Lowest of CUTS with 80 % correct in the blind random reading.

HYPOTHESES = {
    **{k: v for k, v in {**POLICY, **POLITICS}.items() if k not in ("derechos", "indigena")},
    "genero": "el aborto, la violencia de género o los derechos de las mujeres y la diversidad sexual",
    "ddhh": "las violaciones a los derechos humanos, la dictadura militar o la memoria histórica",
    "mapuche": "el conflicto mapuche o los pueblos indígenas",
    "pelea": "una pelea, un insulto o una crítica personal entre políticos",
}
LAYERS = {
    "economia": ("economia", "comercio", "comercio_exterior"),
    "trabajo": ("trabajo",),
    "pensiones": ("pensiones",),
    "social": ("social", "vivienda"),
    "salud": ("salud",),
    "educacion": ("educacion",),
    "recursos": ("recursos", "energia", "agricultura"),
    "ambiente": ("ambiente",),
    "transporte": ("transporte",),
    "seguridad": ("seguridad",),
    "defensa": ("defensa",),
    "indigena": ("mapuche",),
    "migracion": ("migracion",),
    "exterior": ("exterior",),
    "constitucion": ("constitucion",),
    "estado": ("estado",),
    "genero": ("genero",),
    "ddhh": ("ddhh",),
}
NONE = {"politica": (*POLITICS, "pelea"), "otros": ("cultura", "tecnologia")}


def fingerprint():
    """Hash of everything that decides a layer. It travels with every assignment."""
    frozen = [VERSION, MODEL, REVISION, CUT, HYPOTHESES, LAYERS, NONE]
    text = json.dumps(frozen, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def assign(scores, cut=CUT):
    """Layer name, 'politica', 'otros' or 'unknown' for each row of hypothesis scores."""
    table = pd.DataFrame({k: scores[list(v)].max(axis=1) for k, v in {**LAYERS, **NONE}.items()})
    return table.idxmax(axis=1).where(table.max(axis=1) >= cut, "unknown")


def score(texts, keys, batch_pairs=160):
    """Entailment of each hypothesis, independent of the others."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.float16
    )
    model = model.to("cuda").eval()
    entail = {k.lower(): v for k, v in model.config.label2id.items()}["entailment"]
    hypotheses = [f"El asunto de este texto es {HYPOTHESES[k]}." for k in keys]
    order = np.argsort([len(t) for t in texts])[::-1]
    out = np.zeros((len(texts), len(keys)), dtype=np.float32)
    step = max(1, batch_pairs // len(keys))
    with torch.inference_mode():
        for i in range(0, len(texts), step):
            ids = order[i : i + step]
            x = tok(
                [texts[j] for j in ids for _ in keys], hypotheses * len(ids),
                truncation="only_first", max_length=320, padding=True, return_tensors="pt",
            ).to("cuda")  # fmt: skip
            p = model(**x).logits.float().softmax(-1)[:, entail]
            out[ids] = p.reshape(len(ids), -1).cpu().numpy()
    return pd.DataFrame(out, columns=list(keys))


if __name__ == "__main__":
    # Reuse the comparison scores. Only the reworded hypotheses need the model.
    old = pd.read_parquet(OUT / "scores.parquet")
    texts = pd.read_parquet(OUT / "sample.parquet").set_index("doc").text
    new = [k for k in HYPOTHESES if k not in old]
    fresh = score(texts.loc[old.doc].tolist(), new)
    pd.concat([old[["doc", *[k for k in HYPOTHESES if k in old]]], fresh], axis=1).to_parquet(
        OUT / "scores-v1.parquet", index=False
    )
    (OUT / "v1.json").write_text(
        json.dumps({"version": VERSION, "fingerprint": fingerprint()}, indent=1)
    )
