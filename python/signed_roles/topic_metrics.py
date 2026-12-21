"""Quality metrics for open topic partitions of edge evidence.

All functions take plain arrays or frames so they serve any domain. Labels use -1
for documents without a topic. Nothing here reads the sign or polarity of an edge.
"""

import unicodedata
from itertools import combinations

import numpy as np
import pandas as pd


def fold(word):
    return unicodedata.normalize("NFD", word.lower()).encode("ascii", "ignore").decode()


def _words(text):
    return set(text.split())


# Vocabulary that marks a group as organised around who or where, rather than what.
# Folded, lowercase, as produced by the topic vectorizer. Heuristic and documented.
LEXICONS = {
    "party": _words(
        "udi rn renovacion ps ppd pc dc pdc democracia cristiana comunista comunistas "
        "socialista socialistas republicano republicanos evopoli frente amplio revolucion "
        "democratica convergencia comunes pdg radical radicales prsd humanista humanistas "
        "liberal liberales amarillos democratas partido partidos militante militantes "
        "militancia directiva bancada bancadas oficialismo oficialista oposicion opositor "
        "opositores coalicion pacto vamos concertacion mayoria apruebo dignidad colectividad "
        "colectividades derecha izquierda centroderecha centroizquierda"
    ),
    "media": _words(
        "radio cooperativa biobio emol tercera mercurio cnn chilevision mega tvn canal adn "
        "entrevista entrevistado twitter tuit tuiteo instagram diario programa matinal "
        "periodista periodistas prensa emisora columna podcast medio medios tele"
    ),
    "formula": _words(
        "senalo afirmo indico declaro sostuvo agrego manifesto comento planteo expreso "
        "advirtio recalco enfatizo consultado consultada declaraciones palabras frase "
        "conversacion sostuvo acuso replico respondio insistio reitero aseguro "
        "senor senora"
    ),
    "office": _words(
        "ministro ministra senador senadora senadores diputado diputada diputados "
        "presidente presidenta alcalde alcaldesa subsecretario subsecretaria vocero vocera "
        "intendente gobernador gobernadora candidato candidata parlamentario parlamentarios "
        "timonel exministro exministra expresidente expresidenta"
    ),
}


def size_stats(labels):
    labels = np.asarray(labels)
    sizes = pd.Series(labels[labels >= 0]).value_counts().to_numpy()
    if len(sizes) == 0:
        return {"clusters": 0, "unassigned": 1.0}
    share = sizes / sizes.sum()
    ordered = np.sort(sizes)
    n = len(ordered)
    gini = float((2 * np.arange(1, n + 1) - n - 1) @ ordered / (n * ordered.sum())) if n else 0.0
    return {
        "clusters": int(n),
        "unassigned": float((labels < 0).mean()),
        "size_min": int(sizes.min()),
        "size_median": float(np.median(sizes)),
        "size_max": int(sizes.max()),
        "largest_share": float(share.max()),
        "size_gini": gini,
        "effective_topics": float(np.exp(-(share * np.log(share)).sum())),
    }


def npmi(words, binary, vocabulary, top=10):
    """Mean NPMI of word pairs per topic, using document co-occurrence in `binary`.

    `binary` is a documents x vocabulary 0/1 sparse matrix. Pairs that never
    co-occur score -1. Words outside the vocabulary are skipped.
    """
    n = binary.shape[0]
    scores = {}
    for topic, terms in words.items():
        ids = [vocabulary[w] for w in terms[:top] if w in vocabulary]
        if len(ids) < 2:
            scores[topic] = np.nan
            continue
        sub = binary[:, ids]
        joint = (sub.T @ sub).toarray() / n
        single = np.diag(joint)
        values = []
        for i, j in combinations(range(len(ids)), 2):
            if joint[i, j] == 0:
                values.append(-1.0)
            elif joint[i, j] == 1:
                values.append(1.0)
            else:
                pmi = np.log(joint[i, j] / (single[i] * single[j]))
                values.append(pmi / -np.log(joint[i, j]))
        scores[topic] = float(np.mean(values))
    return scores


def diversity(words, top=10):
    """Share of distinct words among the top words of every topic (Dieng et al. 2020)."""
    pooled = [w for terms in words.values() for w in terms[:top]]
    return len(set(pooled)) / len(pooled) if pooled else np.nan


def cohesion(matrix, labels):
    """Per topic mean cosine to its centroid, and mean cosine between centroids."""
    labels = np.asarray(labels)
    topics = np.unique(labels[labels >= 0])
    centroids, inner = [], {}
    for topic in topics:
        rows = matrix[labels == topic]
        centre = rows.mean(axis=0)
        centre /= np.linalg.norm(centre)
        centroids.append(centre)
        inner[int(topic)] = float((rows @ centre).mean())
    if len(centroids) < 2:
        return inner, np.nan
    c = np.vstack(centroids)
    sim = c @ c.T
    return inner, float(sim[np.triu_indices(len(c), 1)].mean())


def term_profile(terms, names, top=10):
    """Count top words that are roster names or belong to each lexicon."""
    terms = [fold(w) for w in terms[:top]]
    counts = {"name": sum(w in names for w in terms)}
    for key, lexicon in LEXICONS.items():
        counts[key] = sum(w in lexicon for w in terms)
    counts["substantive_words"] = len(terms) - sum(
        any(w in lex for lex in [names, *LEXICONS.values()]) for w in terms
    )
    return counts


def actor_profile(edges):
    """Actors, pairs and concentration on the most frequent actor and pair per topic.

    `edges` has columns topic, from_aid and to_aid, one row per edge record.
    """
    rows = []
    for topic, part in edges[edges.topic >= 0].groupby("topic"):
        ends = pd.concat([part.from_aid, part.to_aid])
        pairs = pd.Series(
            list(
                zip(
                    part[["from_aid", "to_aid"]].min(axis=1),
                    part[["from_aid", "to_aid"]].max(axis=1),
                )
            )
        )
        counts = ends.value_counts()
        rows.append(
            {
                "topic": topic,
                "edges": len(part),
                "actors": int(counts.size),
                "pairs": int(pairs.nunique()),
                "top_actor_share": float(counts.iloc[0] / len(part)),
                "top_pair_share": float(pairs.value_counts().iloc[0] / len(part)),
            }
        )
    return pd.DataFrame(rows)


def classify(profile, top_actor_share):
    """Heuristic reading of what organises a topic. Thresholds are stated in the report."""
    if top_actor_share >= 0.4 or profile["name"] >= 3:
        return "persona"
    if profile["party"] >= 3:
        return "partido"
    if profile["media"] + profile["formula"] >= 3:
        return "medio/formula"
    if profile["substantive_words"] <= 4:
        return "generico"
    return "sustantivo"


def actor_overlap(edges, minimum=3):
    """Jaccard overlap of actor sets between topics. An actor counts with >= minimum edges."""
    long = pd.concat(
        [
            edges.loc[edges.topic >= 0, ["topic", "from_aid"]].rename(columns={"from_aid": "aid"}),
            edges.loc[edges.topic >= 0, ["topic", "to_aid"]].rename(columns={"to_aid": "aid"}),
        ]
    )
    counts = long.value_counts()
    keep = counts[counts >= minimum].reset_index()
    sets = keep.groupby("topic").aid.agg(set).to_dict()
    rows = []
    for a, b in combinations(sorted(sets), 2):
        shared = len(sets[a] & sets[b])
        rows.append(
            {
                "topic_a": a,
                "topic_b": b,
                "actors_a": len(sets[a]),
                "actors_b": len(sets[b]),
                "shared": shared,
                "jaccard": shared / len(sets[a] | sets[b]),
            }
        )
    return pd.DataFrame(
        rows, columns=["topic_a", "topic_b", "actors_a", "actors_b", "shared", "jaccard"]
    )


def temporal(docs, all_periods, minimum=5):
    """Per topic: semesters with at least `minimum` documents and peak semester share."""
    table = docs[docs.topic >= 0].groupby(["topic", "period"]).size().unstack(fill_value=0)
    table = table.reindex(columns=all_periods, fill_value=0)
    share = table.div(table.sum(1), axis=0)
    return pd.DataFrame(
        {
            "periods_present": (table >= minimum).sum(1),
            "peak_period_share": share.max(1),
        }
    ).reset_index()


def agreement(a, b):
    """ARI and NMI between two labelings of the same documents."""
    from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

    a, b = np.asarray(a), np.asarray(b)
    both = (a >= 0) & (b >= 0)
    return {
        "ari_all": float(adjusted_rand_score(a, b)),
        "nmi_all": float(normalized_mutual_info_score(a, b)),
        "ari_assigned": float(adjusted_rand_score(a[both], b[both])) if both.sum() > 1 else np.nan,
        "nmi_assigned": float(normalized_mutual_info_score(a[both], b[both]))
        if both.sum() > 1
        else np.nan,
        "jointly_assigned": float(both.mean()),
        "outlier_agreement": float(((a < 0) == (b < 0)).mean()),
    }
