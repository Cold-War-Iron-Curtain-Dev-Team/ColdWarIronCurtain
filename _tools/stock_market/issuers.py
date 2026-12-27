"""Stable issuer registry shared by both compilers. No network or historical price substitutions."""
import csv
import json
from datetime import date
from functools import lru_cache
from itertools import count
from pathlib import Path

HERE = Path(__file__).resolve().parent
VC = HERE.parent / "venture_capital/data/deals.json"
REGISTRY = HERE / "data/issuers.csv"
CATALOG = HERE / "data/catalog.json"
# Hub order is serialized. The first entry is the exchange basket's permanent slot.
HUB_BASES = (0, 3, 3, 1, 0, 1, 1, 3, 3, 4, 1, 0, 3, 1, 6)
VENUES = {0: "nyse", 1: "tokyo", 3: "london", 4: "bombay", 5: "johannesburg", 6: "sao-paulo"}
# US listings outside a domestic basket. The game uses its New York basket for Nasdaq too.
US_LISTINGS = {40, 82, 208, 210, 211, 212, 224, 237, 242, 243}
EXCLUDED = {10: "fund", 78: "network", 83: "Ericsson programme (issuer 77)"}
END = "2004-12-31"
SIGMA = 0.03


@lru_cache(None)
def venture():
    return json.loads(VC.read_text(encoding="utf-8"))


@lru_cache(None)
def record_slots():
    """Slots of the securities with a price record of their own: 0 to 8, and 132 to 137 behind the issuers.

    A slot belongs to the saves that hold it, so neither kind ever moves for the other.
    """
    return frozenset(x["slot"] for x in json.loads(CATALOG.read_text(encoding="utf-8"))["assets"].values())


@lru_cache(None)
def issuers():
    cfg = venture()
    deals = {d["id"]: d for d in cfg["historical_deals"]}
    expected = {i for i, d in deals.items() if d["tag"] != 2} - set(EXCLUDED)
    rows, keys = [], set()
    free = (slot for slot in count() if slot not in record_slots())
    with REGISTRY.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            slot, did = int(row["slot"]), int(row["deal"])
            key, dt, evidence = row["key"], row["record"], row["evidence"]
            if slot != next(free) or key.lower() in keys or did not in expected:
                raise ValueError(f"Duplicate, ineligible or out of order: {row}")
            if row["route"] not in ("project", "venture") or not row["source"].startswith("https://"):
                raise ValueError(f"Check route and source for {key}")
            keys.add(key.lower())
            expected.remove(did)
            deal = deals[did]
            hub = deal["hub"]
            base = 0 if did in US_LISTINGS else HUB_BASES[hub]
            first = None
            if evidence in ("listing", "offer"):
                first = date.fromisoformat(dt).isoformat()
            elif evidence not in ("private", "partial", "unresolved", "later"):
                raise ValueError(f"Unknown date evidence for {key}")
            # Pre-campaign public status is known even for a year-only date.
            prior = bool(dt and dt[:4] < "1949")
            if first and first > END:
                first = None
            rows.append(dict(row, slot=slot, public_id=slot+1, deal=did, home=cfg["hubs"][hub]["tag"], hub=hub,
                             base=base, venue=VENUES[base], sector=deal["sector"], first=first,
                             before_start=prior, sigma=SIGMA))
    if expected:
        raise ValueError(f"Unclassified VC deals: {sorted(expected)}")
    return rows


def runtime_assets(catalog):
    """Add conditional securities to game-facing views, never to historical observations. In slot order."""
    return sorted([*catalog["assets"].values(),
                   *({"ui_key": x["key"], "slot": x["slot"], "name": x["name"]} for x in issuers())],
                  key=lambda x: x["slot"])


def issuer_entries(market):
    for x in issuers():
        venue = market.catalog["venues"][x["venue"]]
        yield {"public_id": str(x["slot"] + 1), "slot": str(x["slot"]), "id": x["key"].lower(),
                   "ui": x["key"], "name": x["name"], "host": venue["host"], "venue_name": venue["name"], "basket": "0"}


def render_registry(market):
    """Generate dense per-slot lookup arrays, a direct deal map and a sorted issue calendar."""
    rows = issuers()
    # A security with a price record has no deal behind it: deal 0 is how the scripts tell it from an issuer.
    record = {}
    for listing in market.catalog["listings"]:
        # Gold and the currencies have no exchange and no host: base -1 is how the scripts tell them.
        base = next((s for s, v in VENUES.items() if v == listing["venue"]), -1)
        record[market.assets[listing["asset"]]["slot"]] = {
            "base": base, "home": market.host(listing["asset"]) or 0, "sector": -1,
            "deal": 0, "initial": 0, "project": 0, "sigma": 0}
    slots = dict(sorted({**record, **{x["slot"]: {
        "base": x["base"], "home": x["home"], "sector": x["sector"], "deal": x["deal"],
        "initial": date.fromisoformat(x["first"]).toordinal()-1 if x["first"] else 0,
        "project": int(x["route"] == "project"), "sigma": x["sigma"]} for x in rows}}.items()))
    if list(slots) != list(range(len(slots))) or len(slots) != len(record) + len(rows):
        raise ValueError("Every slot needs one owner: a security with a record or an issuer.")
    by_id = {x["deal"]: x["slot"] for x in rows}
    by_id[83] = by_id[77]
    schedule = sorted((0 if x["before_start"] else date.fromisoformat(x["first"]).toordinal()-1, x["slot"])
                      for x in rows if x["before_start"] or x["first"])
    fields = {
        **{field: [x[field] for x in slots.values()]
           for field in ("base", "home", "sector", "deal", "initial", "project", "sigma")},
        "date": [a for a, b in schedule], "issue": [b for a, b in schedule],
        "by_deal": [by_id.get(i, -1) for i in range(max(by_id)+1)],
        "hub": HUB_BASES, "exchanges": list(VENUES),
    }
    lines = ["# Generated from issuers.csv. The state and opening prices live in the save.",
             "cwic_ipo_sync = {", "\tif = {",
             f"\t\tlimit = {{ check_variable = {{ global.cwic_ipo_base^num < {len(slots)} }} }}"]
    for field, values in fields.items():
        lines.append(f"\t\tclear_array = global.cwic_ipo_{field}")
        lines.extend(f"\t\tadd_to_array = {{ global.cwic_ipo_{field} = {v} }}" for v in values)
    lines.extend(["\t\tset_variable = { global.cwic_ipo_cursor = 0 }",
                  "\t\tfor_loop_effect = {", "\t\t\tstart = global.cwic_ipo_state^num",
                  "\t\t\tend = global.cwic_ipo_base^num", "\t\t\tvalue = cwic_ip_i"])
    for field in ("state", "day", "stamp", "week", "origin", "anchor", "signal"):
        lines.append(f"\t\t\tadd_to_array = {{ global.cwic_ipo_{field} = 0 }}")
    lines.extend(["\t\t}", "\t}", "}", ""])
    return "\n".join(lines)


def render_ui():
    def selector(name, var, pairs, default):
        return ["defined_text = {", f"\tname = {name}",
                *(f"\ttext = {{ trigger = {{ check_variable = {{ {var} = {n} }} }} localization_key = {key} }}"
                  for n, key in pairs), f"\ttext = {{ localization_key = {default} }}", "}"]
    rows = issuers()
    loc, text = [], []
    for x in rows:
        sec = venture()["sectors"][x["sector"]]["code"]
        venue = {"nyse": "NY", "johannesburg": "JSE"}.get(x["venue"], x["venue"].replace("-", " ").title())
        loc.append(f' CWIC_ipo_detail_{x["slot"]}:0 "{x["home"]} / {sec} / {venue}"')
    for label, var, prefix in (("Detail", "cwic_stock_screen_slot", "detail"), ("Notice", "global.cwic_ipo_last", "name")):
        text.extend(selector("GetCWICIPO"+label, var,
                             [(x["slot"], f'CWIC_ipo_detail_{x["slot"]}' if prefix == "detail"
                               else f'CWIC_stock_{x["key"].lower()}_name') for x in rows], "CWIC_stock_empty"))
    for x in rows:
        when = x["record"] or "before the campaign"
        loc.append(f' CWIC_ipo_prior_{x["slot"]}:0 "{when}"')
    text.extend(selector("GetCWICIPOPrior", "cwic_stock_screen_slot",
                         [(x["slot"], f'CWIC_ipo_prior_{x["slot"]}') for x in rows], "CWIC_stock_empty"))
    filters = ("All venues", "Recent", "New York", "Tokyo", "London", "Bombay", "Jo'burg", "Sao Paulo", "Gold, money")
    for i, label in enumerate(filters):
        loc.append(f' CWIC_ipo_filter_{i}:0 "{label}"')
    text.extend(selector("GetCWICIPOFilter", "cwic_stock_filter",
                         [(i, f"CWIC_ipo_filter_{i}") for i in range(1, len(filters))], "CWIC_ipo_filter_0"))
    for base, label in {0: "NY", 1: "TYO", 3: "LON", 4: "BOM", 5: "JSE", 6: "SAO"}.items():
        loc.append(f' CWIC_ipo_v_{base}:0 "{label}"')
    for key, var in (("Hub", "global.cwic_ipo_hub^v"), ("Firm", "cwic_ip_venue^i"), ("Ask", "cwic_ip_ask_venue")):
        text.extend(selector("GetCWICIPO"+key, var, [(n, f"CWIC_ipo_v_{n}") for n in VENUES], "CWIC_stock_empty"))
        signal = {"Hub": "cwic_ip_window^v", "Firm": "cwic_ip_firm^i", "Ask": "cwic_ip_ask_window"}[key]
        text.extend(selector("GetCWICIPO"+key+"State", signal,
                             [(i, f"CWIC_ipo_w_{i}") for i in range(1, 6)], "CWIC_ipo_w_0"))
    return "\n".join(text)+"\n", "\n".join(loc)+"\n"
