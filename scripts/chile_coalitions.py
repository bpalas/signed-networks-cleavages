"""Party and coalition of each Chile v5 roster actor by half-year.

Never reads signs, camps or predictions. The actor table stays in data/interim.
Only aggregate coverage goes to stdout.
"""

import csv
import hashlib
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/chile_parties")
CONFIG = Path("configs/chile")
EDGES = Path("data/raw/red-v5-chile/edges.parquet")
OUT = Path("data/interim/chile_coalitions.csv")
# Snapshot of 24 December 2026. The live sources keep changing.
HASHES = {
    "diputados.xml": "de57a367561c3f661a7fdaccbfa784244217abd935fcaab92df1a9e09d453089",
    "wd_people.csv": "e9f894e3d986b22662475c566a632374025921ff90fa656c4ac350c9a0a0d800",
    "wd_party.csv": "10bbdde52d87f1c998258e6c58b814d3dd4b2b70d2f32f2de9692a46d00c3936",
    "wikipedia.json": "9c58ef752bf14229021a63cd48d9c8d16bbeaacf72915d53ff16904cd28c119b",
}
CARRY_DAYS = 4 * 365  # one presidential term
PERIODS = [f"{y}H{h}" for y in range(2014, 2026) for h in (1, 2)]
NS = {"x": "http://opendata.camara.cl/camaradiputados/v1"}
LEGISLATURES = {
    "LIV": ("2014-03-11", "2018-03-11"),
    "LV": ("2018-03-11", "2022-03-11"),
    "LVI": ("2022-03-11", "2026-03-11"),
}
MONTHS = dict(
    zip(
        [
            "enero",
            "febrero",
            "marzo",
            "abril",
            "mayo",
            "junio",
            "julio",
            "agosto",
            "septiembre",
            "octubre",
            "noviembre",
            "diciembre",
        ],
        range(1, 13),
    )
)
# Every spelling found in the sources. An unknown one raises an error.
ALIASES = {
    "UDI": "UDI|Unión Demócrata Independiente",
    "RN": "RN|Renovación Nacional",
    "EVOP": "EVOP|EVO|Evópoli|Evolución Política",
    "PRI": "PRI|Partido Regionalista Independiente",
    "REP": "PREP|PRCh|PLR|REP|Partido Republicano de Chile|Partido Republicano",
    "PSC": "PSC|Partido Social Cristiano",
    "PCRIST": "PCC|Partido Cristiano de Chile|Partido Conservador Cristiano",
    "PNL": "PNL|Partido Nacional Libertario",
    "PDG": "PDG|Partido de la Gente",
    "DEM": "DEM|Demócratas",
    "AMPL": "AMPL|Amplitud",
    "CIU": "CIU|Ciudadanos",
    "DC": "DC|PDC|Partido Demócrata Cristiano",
    "PS": "PS|Partido Socialista de Chile|Partido Socialista",
    "PPD": "PPD|Partido por la Democracia",
    "PR": "PR|PRSD|Partido Radical|Partido Radical de Chile|Partido Radical Socialdemócrata",
    "PC": "PC|PCCh|Partido Comunista de Chile|Partido Comunista",
    "IC": "IC|Izquierda Ciudadana|Izquierda Ciudadana de Chile",
    "MAS": "MAS|AMA|Movimiento Amplio Social",
    "PAIS": "PAIS|País",
    "PRO": "PRO|Partido Progresista",
    "PL": "PL|LIBERAL|Partido Liberal de Chile|Partido Liberal",
    "FRVS": "FRVS|FREVS|Federación Regionalista Verde Social",
    "AH": "PAH|AH|Acción Humanista",
    "PH": "PH|Partido Humanista|Partido Humanista de Chile",
    "PEV": "PEV|Partido Ecologista Verde de Chile|Partido Ecologista Verde",
    "IGUAL": "IGUAL|Partido Igualdad|Igualdad",
    "CS": "CS|PCS|Convergencia Social",
    "RD": "RD|Revolución Democrática",
    "COM": "COMUNES|Comunes",
    "FA": "FA|Frente Amplio",
    "IND": "IND|Ind.|Independiente|Independientes|político independiente|Candidato independiente",
}
PARTY = {}


def tokens(text):
    text = unicodedata.normalize("NFKD", str(text).lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z ]", " ", text).split()


for _code, _names in ALIASES.items():
    for _name in _names.split("|"):
        PARTY[" ".join(tokens(_name))] = _code


def party(text):
    """Return (party, pact). 'Ind-RN' is an independent elected on or sitting with RN."""
    text = re.sub(r"\([^)]*\)", "", text).strip(" .'")
    match = re.match(r"(?i)ind(?:ependiente)?\.?\s*(?:[-–/]|pro)\s*(.+)", text)
    if match:
        inner = PARTY.get(" ".join(tokens(match[1])))
        return ("IND", inner) if inner else None
    code = PARTY.get(" ".join(tokens(text)))
    return (code, "") if code else None


def plain(text):
    text = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"\[\[(?:Archivo|File|Imagen)[^\]]*\]\]", "", text)
    text = re.sub(r"\{\{(?:nowrap|small)\|([^{}]*)\}\}", r"\1", text)
    return re.sub(r"\{\{[^{}]*\}\}|'''?|</?small>|&nbsp;", " ", text)


def cells(text):
    """Table rows as lists of cells, without markup attributes."""
    for row in re.split(r"\n\|-[^\n]*", plain(text)):
        parts = re.split(r"\n\s*[|!]|\|\||!!", row)
        yield [re.sub(r"^[^\[\]|]*=\s*\"?[^\[\]|]*\|(?!\|)", "", p).strip() for p in parts]


def shown(text):
    return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text).strip()


def person(text):
    """All name tokens in a cell, from both link target and link text."""
    text = re.sub(r"\([^)]*\)", "", text)
    return frozenset(tokens(re.sub(r"[\[\]|]", " ", text)))


def surname(text):
    """First surname of a displayed name with two surnames."""
    words = tokens(re.sub(r"\([^)]*\)", "", shown(text)))
    return words[-2] if len(words) > 2 else ""


def record(who, value, start, end, source, kind, last=""):
    return {
        "who": who,
        "last": last,
        "party": value[0],
        "pact": value[1],
        "start": start,
        "end": end,
        "source": source,
        "kind": kind,
    }


def chamber():
    for item in ET.parse(RAW / "diputados.xml").getroot():

        def get(key, item=item):
            return tokens(item.findtext("x:" + key, "", NS))

        name = {
            "first": set(get("Nombre") + get("Nombre2")),
            "last": set(get("ApellidoPaterno")),
            "all": set(
                get("Nombre") + get("Nombre2") + get("ApellidoPaterno") + get("ApellidoMaterno")
            ),
        }
        for m in item.iterfind(".//x:Militancia", NS):
            alias = m.findtext("x:Partido/x:Alias", "", NS)
            start = m.findtext("x:FechaInicio", "", NS)[:10]
            end = m.findtext("x:FechaTermino", "", NS)[:10] or "9999-12-31"
            value = party(alias)
            if value is None:
                if end >= "2014-03-11":
                    raise ValueError(f"Unknown party {alias}")
                continue
            if alias == "PCC" and start < "2018":
                value = ("PC", "")
            yield record(name, value, start, end, "Cámara de Diputados", "camara")


def dates(text):
    found = [
        f"{y}-{MONTHS[m.lower()]:02d}-{int(d):02d}"
        for d, m, y in re.findall(r"(\d{1,2})\s*\.?\s*°?\s+de\s+(\w+)\s+(?:de\s+)?(\d{4})", text)
        if m.lower() in MONTHS
    ]
    return found[0], (max(found) if len(found) > 1 else "9999-12-31")


def cabinets(pages):
    for title, page in pages.items():
        if not title.startswith("Anexo:Gabinetes"):
            continue
        for row in cells(page["text"]):
            for k in range(len(row) - 2):
                value = party(shown(row[k + 1]))
                if value and re.search(r"\d{4}", row[k + 2]) and row[k]:
                    try:
                        start, end = dates(row[k + 2])
                    except IndexError:
                        continue
                    yield record(
                        person(row[k]), value, start, end, title, "gabinete", surname(row[k])
                    )


def legislature(pages):
    """Both houses. Chamber lists only add the pact of independents, see pact()."""
    for number, (start, end) in LEGISLATURES.items():
        title = f"{number} periodo legislativo del Congreso Nacional de Chile"
        text = pages[title]["text"]
        cut = re.search(r"\n==\s*Cámara", text).start()
        upper, lower = (x.split("=== Cambios de afiliación")[0] for x in (text[:cut], text[cut:]))
        rows = [("senado", r) for r in cells(upper)] + [("lista", r) for r in cells(lower)]
        for kind, row in rows:
            for k in range(len(row) - 1):
                names, labels = (re.split(r"<br\s*/?>", row[j]) for j in (k, k + 1))
                values = [party(shown(x)) for x in labels]
                if len(names) == len(labels) and all(values) and all("[[" in n for n in names):
                    for name, value in zip(names, values):
                        if not party(shown(name)) and len(person(name)) > 1:
                            yield record(
                                person(name), value, start, end, title, kind, surname(name)
                            )


def changes():
    with (CONFIG / "senate_changes.csv").open() as f:
        for r in csv.DictReader(f):
            yield record(
                person(r["name"]),
                (r["party"], r["pact"]),
                r["start"],
                r["end"],
                r["source"],
                "cambio",
            )


def infoboxes(pages):
    """Party field of biography pages. Years only, so changes are placed at mid-year."""
    pages = {k: v for k, v in pages.items() if not k.startswith("Anexo") and " periodo " not in k}
    for title, page in pages.items():
        text = re.sub(r"\{\{(?:small(?:er)?|nowrap)\|([^{}]*)\}\}", r"\1", page["text"][:9000])
        field = re.search(r"(?m)^\s*\|\s*partido(?: político)?\s*=\s*(\S.*)$", plain(text))
        if not field or len(tokens(re.sub(r"\([^)]*\)", "", title))) < 2:
            continue
        entries = re.split(r"<br\s*/?>", shown(field[1]))
        for entry in entries:
            entry = re.sub(r"^\s*\d+px\s*", "", entry)
            label = re.sub(r"^\s*(?:\d+x?\d*px\S*)?\s*", "", entry.split("(")[0])
            value = party(label)
            if not value:
                continue
            note = entry.partition("(")[2]
            spans = re.findall(r"(\d{4})\s*[-–]\s*(\d{4}|pres\w*|actual\w*)?", note)
            if not spans and (m := re.search(r"(desde|hasta)\s*(\d{4})", note)):
                spans = [(m[2], "")] if m[1] == "desde" else [("0000", m[2])]
            for a, b in spans:
                start = a if a == "0000" else f"{a}-07-01"
                end = f"{b}-06-30" if b[:1].isdigit() else "9999-12-31"
                yield record(person(title), value, start, end, title, "ficha")
            if not spans and len(entries) == 1:
                yield record(person(title), value, "", "", title, "ficha")


def wikidata():
    people = pd.read_csv(RAW / "wd_people.csv", dtype=str).fillna("")
    people = people[people.born.str[:4].between("1930", "2005")].drop_duplicates("p")
    rows = pd.read_csv(RAW / "wd_party.csv", dtype=str).fillna("")
    groups = dict(list(rows.groupby("p")))
    for p in people.itertuples():
        names = [
            frozenset(tokens(n)) for n in [p.pLabel, *p.alias.split("|")] if len(tokens(n)) > 1
        ]
        found = []
        if p.p in groups:
            for r in groups[p.p].itertuples():
                value = party(r.partyLabel)
                if value:
                    found.append((value, r.s[:10], r.e[:10]))
        yield p.p.rsplit("/", 1)[-1], names, found


def roster(edges=EDGES):
    e = pd.read_parquet(
        edges,
        columns=["period", "from_aid", "to_aid", "from_type", "to_type", "from_name", "to_name"],
    )
    parts = []
    for side in ("from", "to"):
        x = e[e[f"{side}_type"] == "roster_actor"]
        parts.append(
            x[[f"{side}_aid", f"{side}_name", "period"]].set_axis(["aid", "name", "period"], axis=1)
        )
    data = pd.concat(parts)
    data["aid"] = data.aid.astype(int)
    seen = data.groupby(["aid", "period"]).size().rename("mentions").reset_index()
    names = data.drop_duplicates("aid").set_index("aid").name.sort_index()
    return names, seen


def in_chamber(name, who):
    t = set(tokens(name))
    return t <= who["all"] and who["last"] <= t and bool(who["first"] & t)


def namesakes(a, b):
    """Do two full names belong to different people?

    Each must have a second surname and a word the other lacks. Words that
    differ by a letter or two are spellings of the same name.
    """
    left, right = a - b, b - a
    if min(len(a), len(b)) < 3 or not left or not right:
        return False
    return not any(SequenceMatcher(None, x, y).ratio() > 0.8 for x in left for y in right)


def match(names):
    """Records per actor. A record that fits several actors, or two people, is dropped."""
    bag = {a: frozenset(tokens(n)) for a, n in names.items()}
    alias = {person(r["page"]): frozenset(tokens(r["name"])) for r in config("names.csv")}
    confused = set()
    pages = json.loads((RAW / "wikipedia.json").read_text())
    found, undated, dropped, full = defaultdict(list), {}, 0, {}
    members = defaultdict(list)
    for r in chamber():
        members[frozenset(r["who"]["all"])].append(r)
    for a, name in names.items():
        hits = [k for k, rs in members.items() if in_chamber(name, rs[0]["who"])]
        if len(hits) == 1:
            found[a] += members[hits[0]]
            full[a] = hits[0]
        dropped += len(hits) > 1
    for r in [*cabinets(pages), *changes(), *legislature(pages), *infoboxes(pages)]:
        r["who"] = alias.get(r["who"], r["who"])
        hits = [a for a, t in bag.items() if len(t) > 1 and t <= r["who"]]
        if not hits and len(r["who"]) > 1:
            hits = [a for a, t in bag.items() if r["who"] <= t]
        if len(hits) == 1:
            if hits[0] in full and namesakes(full[hits[0]], r["who"]):
                # Someone whose second surname is the actor's first is not a match.
                if r["last"] and r["last"] != tokens(names[hits[0]])[-1]:
                    continue
                confused.add(hits[0])
            if r["start"]:
                found[hits[0]].append(r)
            else:
                undated[hits[0]] = r
        dropped += len(hits) > 1
    people = list(wikidata())
    for a, t in bag.items():
        exact = [p for p in people if t in p[1]]
        hits = exact or [p for p in people if any(t <= n for n in p[1])]
        if len(hits) != 1:
            dropped += len(hits) > 1
            continue
        who, _, rows = hits[0]
        for value, start, end in rows:
            if start or end:
                found[a].append(
                    record(
                        None,
                        value,
                        start or "0000",
                        end or "9999-12-31",
                        f"Wikidata {who}",
                        "wikidata",
                    )
                )
        values = {v for v, s, e in rows if not e}
        if len(values) == 1 and a not in undated:
            undated[a] = record(None, values.pop(), "", "", f"Wikidata {who}", "wikidata")
    for a in confused:
        found.pop(a, None)
        undated.pop(a, None)
    for g in config("governments.csv"):
        t = frozenset(tokens(g["president"]))
        for a in [a for a, b in bag.items() if b == t]:
            if g["pact"]:
                found[a].append(
                    record(t, ("IND", g["pact"]), g["start"], g["end"], g["source"], "presidencia")
                )
    return found, undated, dropped, confused


ORDER = {
    "presidencia": 0,
    "camara": 1,
    "cambio": 2,
    "gabinete": 3,
    "senado": 4,
    "ficha": 5,
    "lista": 6,
    "wikidata": 7,
}


def at(records, undated, day, parties):
    """Best record for one day, with the kind of evidence behind it.

    Among records of one kind the latest start wins. No label is used before
    the party existed or, when carried over, after it ended.
    """
    limits = {c: (p["start"], p["end"]) for c, p in parties.items()}

    def exists(r):
        start, end = limits.get(r["party"], ("", "9999"))
        return start <= day <= end

    live = [r for r in records if r["start"] and r["start"] <= day <= r["end"]]
    if live:
        first = min(ORDER[r["kind"]] for r in live)
        best = max((r for r in live if ORDER[r["kind"]] == first), key=lambda r: r["start"])
        if best["party"] == "IND" and not best["pact"]:
            pacts = [r for r in live if r["party"] == "IND" and r["pact"]]
            if pacts:
                best = min(pacts, key=lambda r: ORDER[r["kind"]])
        return best, "fechada"
    when = pd.Timestamp(day)

    def gap(r):
        edge = r["end"] if r["end"] < day else r["start"]
        return abs((when - pd.Timestamp(edge)).days)

    near = [r for r in records if r["start"] > "1900" and gap(r) <= CARRY_DAYS and exists(r)]
    if near:
        return min(near, key=lambda r: (gap(r), ORDER[r["kind"]])), "extendida"
    if undated and exists(undated):
        return undated, "sin_fecha"
    return None, "sin_etiqueta"


def midpoint(period):
    """1 April or 1 October, so the first half follows the March change of government."""
    return f"{period[:4]}-{'04' if period.endswith('1') else '10'}-01"


def config(name):
    with (CONFIG / name).open() as f:
        return [
            {k: v or "9999-12-31" if k == "end" else v for k, v in r.items()}
            for r in csv.DictReader(f)
        ]


def coalition(code, day, rules, parties):
    """Coalition of a party. A party outside every coalition stands on its own."""
    for r in rules:
        if r["party"] == code and r["start"] <= day < r["end"]:
            return r["coalition"], r["pole"]
    # The three founding parties merged into Frente Amplio in 2024.
    return "Frente Amplio" if code == "FA" else code, parties[code]["pole"]


def build(names):
    found, undated, dropped, confused = match(names)
    rules, governments = config("coalitions.csv"), config("governments.csv")
    parties = {r["party"]: r for r in config("parties.csv")}
    rows = []
    for a, name in names.items():
        for period in PERIODS:
            day = midpoint(period)
            r, evidence = at(found[a], undated.get(a), day, parties)
            gov = next(g for g in governments if g["start"] <= day < g["end"])
            row = {
                "aid": a,
                "name": name,
                "period": period,
                "day": day,
                "evidence": evidence,
                "party": "",
                "pact": "",
                "coalition": "",
                "pole": "",
                "coalition_in_government": "",
                "source": "",
                "source_start": "",
                "source_end": "",
            }
            if r:
                code = r["pact"] or r["party"]
                row |= {
                    "party": r["party"],
                    "pact": r["pact"],
                    "source": r["source"],
                    "source_start": r["start"],
                    "source_end": r["end"],
                }
                if code != "IND":
                    row["coalition"], row["pole"] = coalition(code, day, rules, parties)
                    row["coalition_in_government"] = int(code in gov["parties"].split())
            minister = any(
                x["kind"] == "gabinete" and x["start"] <= day <= x["end"] for x in found[a]
            )
            row["in_office"] = int(minister or set(tokens(gov["president"])) <= set(tokens(name)))
            rows.append(row)
    return pd.DataFrame(rows), found, dropped, confused


def agreement(found):
    """Share of days' labels on which two dated sources agree, at each reference date."""
    count = defaultdict(lambda: [0, 0])
    for records in found.values():
        for period in PERIODS:
            day = midpoint(period)
            live = {}
            for r in sorted(records, key=lambda r: r["start"]):
                if r["start"] <= day <= r["end"]:
                    live[r["kind"]] = r["party"]
            kinds = sorted(live, key=ORDER.get)
            for i, x in enumerate(kinds):
                for y in kinds[i + 1 :]:
                    count[x, y][0] += live[x] == live[y]
                    count[x, y][1] += 1
    return count


def coverage(table, seen):
    data = seen.merge(table, on=["aid", "period"])
    data["term"] = pd.cut(
        data.period.str[:4].astype(int),
        [2013, 2017, 2021, 2025],
        labels=["2014-2017", "2018-2021", "2022-2025"],
    )
    for term, x in data.groupby("term", observed=True):
        actors = x.aid.nunique()
        for name, ok in {
            "partido o independiente": x.party != "",
            "coalición": x.coalition != "",
            "polo": x.pole != "",
            "coalición con evidencia fechada": (x.coalition != "") & (x.evidence == "fechada"),
            "coalición fechada o extendida": (x.coalition != "")
            & x.evidence.isin(["fechada", "extendida"]),
        }.items():
            yield {
                "term": term,
                "label": name,
                "actors": actors,
                "labelled": x[ok].aid.nunique(),
                "actor_periods": len(x),
                "labelled_periods": int(ok.sum()),
                "share_mentions": x.mentions[ok].sum() / x.mentions.sum(),
            }


def verify():
    for name, expected in HASHES.items():
        if hashlib.sha256((RAW / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected version of {name}")


if __name__ == "__main__":
    verify()
    names, seen = roster()
    table, _, dropped, confused = build(names)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False)
    print(pd.DataFrame(coverage(table, seen)).to_csv(index=False, float_format="%.4f"), end="")
