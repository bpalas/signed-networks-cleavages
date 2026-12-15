"""Download the signed Netzschleuder networks selected for the prevalence study."""

from __future__ import annotations

import json
import re
import sys
import urllib.request

from signed_roles.paths import DATA_RAW
from signed_roles.sources import USER_AGENT, fetch

CATALOG_URL = "https://networks.skewed.de/api/nets?full=True"
FILE_URL = "https://networks.skewed.de/net/{name}/files/{net}.csv.zip"

# None: every network of the collection. Excluded on purpose: un_votes (bipartite,
# needs a projection), wiki_link_dyn (sign is link creation or removal), the
# unsigned Fedivertex graphs and epinions (same data as signed_social_media).
SELECTION = {
    "chess": None,
    "collins_philosophers": None,
    "signed_social_media": None,
    "slashdot_zoo": None,
    "flying_teams": None,
    "football_league_results": None,
    "human_cranium": None,
    "new_guinea_tribes": None,
    "newcomb_fraternity": None,
    "omnipath": "latest",
    "trrust": None,
    "reddit_hyperlinks": ["hyperlinks"],
    "sampson_monastery": ["longitudinal"],
    "wiki_users": None,
    "wikiconflict": None,
    "elec": None,
    "convote_mentions": None,
    "slovene_parties": None,
    "signed_social_relations": ["monastery", "eastern_college"],
    "fedivertex": "lemmy_blocks",
    "us_congress": "senates",
    "us_rollcall": "senates",
}


def load_catalog() -> dict:
    request = urllib.request.Request(CATALOG_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)


def pick(nets: list[str], rule) -> list[str]:
    if rule is None:
        return nets
    if rule == "latest":
        return [sorted(nets)[-1]]
    if rule == "senates":
        return sorted((n for n in nets if re.fullmatch(r"S\d+", n)), key=lambda n: int(n[1:]))
    if rule == "lemmy_blocks":
        return sorted(n for n in nets if n.startswith("lemmy_federation_with_blocks_"))
    return list(rule)


def main() -> None:
    catalog = load_catalog()
    for name, rule in SELECTION.items():
        meta = catalog[name]
        if meta.get("restricted"):
            print(f"skip {name}: restricted", flush=True)
            continue
        note = f"Netzschleuder collection '{name}'; terms of the original source: {meta.get('url')} [verificar]"
        for net in pick(meta["nets"], rule):
            fetch(FILE_URL.format(name=name, net=net), f"netzschleuder/{name}", f"{net}.csv.zip", note)
        (DATA_RAW / f"netzschleuder/{name}/catalog.json").write_text(
            json.dumps({k: meta[k] for k in ("title", "description", "url", "citation", "tags")}, indent=2),
            encoding="utf-8",
        )
        print(f"done {name}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
