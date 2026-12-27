"""Render the HOI4 market entries from the same catalogue served over HTTP."""

import re
import unicodedata
from pathlib import Path

from engine_reference import generator
from history_path import game_day
from issuers import issuer_entries, render_registry, render_ui
from market_data import REFERENCE_KINDS, iso_date

TEMPLATES = Path(__file__).parent / "templates"
FILES = {
    "constants.txt.in": "common/script_constants/CWIC_Stock_Market_API.txt",
    "catalog_effects.txt.in": "common/scripted_effects/CWIC_Stock_Market_Catalog.txt",
    "random.txt.in": "common/scripted_effects/CWIC_Stock_Market_Random.txt",
    "decisions.txt.in": "common/decisions/CWIC_Stock_Market_Decisions.txt",
    "scripted_loc.txt.in": "common/scripted_localisation/CWIC_Stock_Market_Loc.txt",
    "english.yml.in": "localisation/english/CWIC_Stock_Market_l_english.yml",
}


def game_name(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def dated_name(ui, asset):
    """A firm that changed its name goes through a scripted text: (what the entry prints, the selector, its keys)."""
    changes = asset.get("names", [])
    if not changes:
        return game_name(asset["name"]), "", ""
    key = f"CWIC_stock_{ui.lower()}_called"
    lines = ["defined_text = {", f"\tname = GetCWICStock{ui}Name"]
    for index, change in reversed(list(enumerate(changes, 1))):
        lines += ["\ttext = {", f"\t\ttrigger = {{ check_variable = {{ global.cwic_stock_day > {game_day(iso_date(change['from'])) - 1} }} }}",
                  f"\t\tlocalization_key = {key}_{index}", "\t}"]
    lines += [f"\ttext = {{ localization_key = {key}_0 }}", "}", ""]
    called = [asset["name"], *(change["name"] for change in changes)]
    return (f"[GetCWICStock{ui}Name]", "\n".join(lines),
            "".join(f' {key}_{index}:0 "{game_name(name)}"\n' for index, name in enumerate(called)))


def game_entries(market):
    entries = []
    ui_keys = set()
    for key, asset in sorted(market.assets.items(), key=lambda pair: pair[1]["slot"]):
        listings = [row for row in market.catalog["listings"] if row["asset"] == key]
        if len(listings) != 1:
            raise ValueError(f"The game needs a venue lifecycle for {key}.")
        listing = listings[0]
        ui = asset["ui_key"]
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", ui) or ui.lower() in ui_keys:
            raise ValueError(f"Invalid or duplicate game UI key for {key}: {ui}")
        ui_keys.add(ui.lower())
        if asset["kind"] not in {"basket", "common_stock", *REFERENCE_KINDS}:
            raise ValueError(f"Unknown game asset kind for {key}.")
        if "reference" not in asset and (type(asset["initial_points"]) is not int or asset["initial_points"] <= 0):
            raise ValueError(f"Missing positive opening quote for {key}.")

        name, selector, names = dated_name(ui, asset)
        entry = {
            "public_id": str(asset["slot"] + 1),
            "slot": str(asset["slot"]), "id": ui.lower(), "ui": ui, "name": name,
            "host": str(market.host(key) or 0),
            "venue_name": game_name(market.catalog["venues"][listing["venue"]]["name"]),
            "basket": str(int(asset["kind"] == "basket")),
            "from": listing["from"],
            "before_listing": str(game_day(iso_date(listing["from"])) - 1),
            "name_selector": selector, "name_keys": names, "still_listed": "", "not_ended": "",
        }
        if "reference" in asset:
            entry["issuer"] = f"[{asset['issuer']}.GetName]" if "issuer" in asset else "None"  # the longest name just fits its box
        if "until" in listing:
            ending = listing["ending"]
            last = game_day(iso_date(listing["until"])) - 1
            condition = f"NOT = {{ check_variable = {{ global.cwic_stock_day > {last} }} }}"
            entry.update({
                "last_day": str(last), "pays": str(int(ending["paid"])), "ending": game_name(ending["text"]),
                "still_listed": " " + condition, "not_ended": f"\t\t\t{condition} # Until {listing['until']}.\n",
            })
        entries.append(entry)
    return entries


def scalars(market, entries):
    """Single values the templates may name as @key@."""
    engine = market.catalog["engine"]
    values = {"count": str(len(entries)), "normal_size": str(engine["normal_table_size"])}
    for letter, name in (("a", "weekly_a"), ("b", "weekly_b"), ("d", "daily")):
        modulus, multiplier, quotient, remainder = generator(engine["generators"][name])
        values.update({f"{letter}_modulus": str(modulus), f"{letter}_multiplier": str(multiplier),
                       f"{letter}_quotient": str(quotient), f"{letter}_remainder": str(remainder),
                       f"{letter}_last": str(modulus - 1)})
    values["history"] = r"\n".join(f"[GetCWICStock{e['ui']}History]" for e in entries)
    return values


def render_catalog(market, mod):
    record = game_entries(market)
    ended = [entry for entry in record if "last_day" in entry]
    reference = [entry for entry in record if "issuer" in entry]
    entries = sorted(record + list(issuer_entries(market)), key=lambda entry: int(entry["slot"]))
    keys = [x["id"] for x in entries]
    if [int(entry["slot"]) for entry in entries] != list(range(len(entries))):
        raise ValueError("Game slots must be consecutive. Append new securities behind the last one.")
    if len(set(keys)) != len(keys) or not all(re.fullmatch(r"[a-z][a-z0-9_]*", key) for key in keys):
        raise ValueError("Every stock constant must be unique and script-safe")
    labels, english = render_ui()
    yield mod / "common/scripted_effects/CWIC_Stock_Market_Issuers.txt", render_registry(market).encode("utf-8")
    values = scalars(market, entries)

    def expand(match, group=entries):
        return "".join(re.sub(r"@(\w+)@", lambda token, entry=entry: entry[token[1]], match[1]) for entry in group)

    for template, destination in FILES.items():
        source = (TEMPLATES / template).read_text(encoding="utf-8")
        source = re.sub(r"@core_asset@\n(.*?)@end_asset@\n", lambda m: expand(m, record), source, flags=re.DOTALL)
        source = re.sub(r"@ended_asset@\n(.*?)@end_asset@\n", lambda m: expand(m, ended), source, flags=re.DOTALL)
        source = re.sub(r"@reference_asset@\n(.*?)@end_asset@\n", lambda m: expand(m, reference), source, flags=re.DOTALL)
        if template == "scripted_loc.txt.in":
            source += labels
        if template == "english.yml.in":
            source += english
        result = re.sub(r"@each_asset@\n(.*?)@end_asset@\n", expand, source, flags=re.DOTALL)
        result = re.sub(r"@(\w+)@", lambda token: values[token[1]], result)
        encoding = "utf-8-sig" if destination.endswith(".yml") else "utf-8"
        yield mod / destination, result.encode(encoding)
