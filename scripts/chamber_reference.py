"""Build a private, dated benchmark for the public Chile network from Chamber records.

The input JSON mirrors WSDiputado.asmx/retornarDiputados at opendata.camara.cl.
Only the two name columns are read from the network. All labels come from
dated memberships and B10 rules (df63b2d). No independent's pact is inferred.
Each unique name spelling is kept as it appears in the network. A unique
Chamber match does not exclude namesakes outside that roster.
"""

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

SOURCE = (
    "https://raw.githubusercontent.com/elaval/datos-abiertos-camara/"
    "063c6a8b38e0b63252a2356032bb04f0beb7c467/data/diputados.json"
)
SHA256 = "91d537fb7e151c48d585fcdbac17d55b8816b6af7afe4769b3682867bd06c3d5"
FIELDS = (
    "name",
    "member_id",
    "day",
    "evidence",
    "party",
    "pact",
    "coalition",
    "coalition_in_government",
    "source_start",
    "source_end",
)
ALIASES = {
    "COMUNES": "COM",
    "LIBERAL": "PL",
    "PAH": "AH",
    "PCC": "PCRIST",
    "PCS": "CS",
    "PREP": "REP",
}


def tokens(name):
    plain = unicodedata.normalize("NFKD", (name or "").casefold()).encode("ascii", "ignore")
    return tuple(re.findall("[a-z]+", plain.decode()))


def index_members(members):
    """Exact ordered names and paternal surname, optional second name and surname."""
    lookup = defaultdict(set)
    for person in members:
        first, middle, last, second = (
            tokens(person[k]) for k in ("Nombre", "Nombre2", "ApellidoPaterno", "ApellidoMaterno")
        )
        if not first or not last:
            continue
        for given in (first, first + middle):
            for family in (last, last + second):
                lookup[given + family].add(person["Id"])
    return lookup


def memberships(person):
    history = (person.get("Militancias") or {}).get("Militancia") or []
    for record in history if isinstance(history, list) else [history]:
        start, end = record["FechaInicio"][:10], record["FechaTermino"][:10]
        code = record["Partido"]["Alias"]
        party = ALIASES.get(code, code)
        yield start, end, party


def load_config(config, name):
    with (config / f"{name}.csv").open(encoding="utf-8") as stream:
        return [{**r, "end": r["end"] or "9999-12-31"} for r in csv.DictReader(stream)]


def create(names, members, config):
    lookup = index_members(members)
    history = {x["Id"]: list(memberships(x)) for x in members}
    rules = load_config(config, "coalitions")
    parties = {r["party"]: r for r in load_config(config, "parties")}
    governments = load_config(config, "governments")
    rows, counts, ids = [], Counter(), set()
    for name in sorted(names):
        hits = lookup.get(tokens(name), set())
        if len(hits) != 1:
            counts["ambiguous_names" if hits else "unmatched_names"] += 1
            continue
        identity = next(iter(hits))
        counts["matched_names"] += 1
        for year in range(2014, 2026):
            for month in ("04", "10"):
                day = f"{year}-{month}-01"
                live = [r for r in history[identity] if r[0] <= day <= r[1]]
                if not live:
                    continue
                if len({r[2] for r in live}) != 1:
                    counts["ambiguous_memberships"] += 1
                    continue
                start, end, code = max(live)
                coalition = government = ""
                if code != "IND":
                    if code not in parties:
                        counts["unknown_party"] += 1
                        continue
                    party = parties[code]
                    if not party["start"] <= day <= party["end"]:
                        counts["outside_party_lifetime"] += 1
                        continue
                    (gov,) = [g for g in governments if g["start"] <= day < g["end"]]
                    government = int(code in gov["parties"].split())
                    matches = {
                        r["coalition"]
                        for r in rules
                        if r["party"] == code and r["start"] <= day < r["end"]
                    }
                    if len(matches) > 1:
                        raise ValueError(f"Multiple coalition rules for {code} on {day}")
                    coalition = next(iter(matches), "Frente Amplio" if code == "FA" else code)
                rows.append(
                    (name, identity, day, "fechada", code, "", coalition, government, start, end)
                )
                ids.add(identity)
    counts["distinct_members"] = len(ids)
    counts["distinct_spellings"] = len({r[0] for r in rows})
    counts["rows"] = len(rows)
    return rows, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--network", type=Path, required=True)
    parser.add_argument("--chamber", type=Path, required=True, help=f"JSON from {SOURCE}")
    parser.add_argument("--config", type=Path, default=Path("configs/chile"))
    parser.add_argument("--output", type=Path, required=True, help="Private CSV, outside Git")
    args = parser.parse_args()
    raw = args.chamber.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError(f"Unexpected Chamber snapshot. Obtain the JSON from {SOURCE}")
    members = json.loads(raw)["DiputadosColeccion"]["Diputado"]
    names = pq.read_table(args.network, columns=["actor_1", "actor_2"])
    roster = set(names[0].to_pylist()) | set(names[1].to_pylist())
    rows, counts = create(roster, members, args.config)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        args.output.chmod(0o600)
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
