"""Render the HOI4 market entries from the same catalogue served over HTTP."""

import re
from pathlib import Path


TEMPLATES = Path(__file__).parent / "templates"
FILES = {
    "catalog_effects.txt.in": "common/scripted_effects/CWIC_Stock_Market_Catalog.txt",
    "decisions.txt.in": "common/decisions/CWIC_Stock_Market_Decisions.txt",
    "scripted_loc.txt.in": "common/scripted_localisation/CWIC_Stock_Market_Loc.txt",
    "english.yml.in": "localisation/english/CWIC_Stock_Market_l_english.yml",
}


def game_entries(market):
    entries = []
    ui_keys = set()
    for key, asset in sorted(market.assets.items(), key=lambda pair: pair[1]["slot"]):
        listings = [row for row in market.catalog["listings"] if row["asset"] == key]
        if len(listings) != 1 or "until" in listings[0]:
            raise ValueError(f"The game needs a venue lifecycle for {key}.")
        listing = listings[0]
        if asset["slot"] != len(entries):
            raise ValueError(f"Game slots must be consecutive at {key}.")
        ui = asset["ui_key"]
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", ui) or ui.lower() in ui_keys:
            raise ValueError(f"Invalid or duplicate game UI key for {key}: {ui}")
        ui_keys.add(ui.lower())
        if asset["kind"] not in {"basket", "common_stock"}:
            raise ValueError(f"Unknown game asset kind for {key}.")
        if type(asset["initial_millions"]) is not int or asset["initial_millions"] <= 0:
            raise ValueError(f"Missing positive opening valuation for {key}.")
        entries.append({
            "slot": str(asset["slot"]), "id": ui.lower(), "ui": ui, "name": asset["name"],
            "host": market.catalog["venues"][listing["venue"]]["host"],
            "basket": str(int(asset["kind"] == "basket")), "seed": str(asset["initial_millions"]),
            "from": ".".join(str(int(part)) for part in listing["from"].split("-")),
        })
    return entries


def render_catalog(market, mod):
    entries = game_entries(market)

    def expand(match):
        return "".join(re.sub(r"@(\w+)@", lambda token: entry[token[1]], match[1]) for entry in entries)

    for template, destination in FILES.items():
        source = (TEMPLATES / template).read_text(encoding="utf-8")
        result = re.sub(r"@each_asset@\n(.*?)@end_asset@\n", expand, source, flags=re.S)
        result = result.replace("@count@", str(len(entries)))
        result = result.replace("@orders@", "".join(f"[GetCWICStock{e['ui']}Order]" for e in entries))
        result = result.replace("@history@", r"\n".join(f"[GetCWICStock{e['ui']}History]" for e in entries))
        encoding = "utf-8-sig" if destination.endswith(".yml") else "utf-8"
        yield mod / destination, result.encode(encoding)
