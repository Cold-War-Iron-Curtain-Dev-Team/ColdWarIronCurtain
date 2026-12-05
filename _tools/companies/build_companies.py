#!/usr/bin/env python3
"""
CWIC companies (MNC): build + check.

  companies.csv          one row per company: key, name, sector, invite_event,
                         available_from (yyyy.m.d, optional), any_bloc (yes = state-owned, skips the bloc check)
  templates.txt          per-company effects    -> common/scripted_effects/CWIC_MNC_Generated_Effects.txt
  triggers_template.txt  per-company triggers   -> common/scripted_triggers/cwic_mnc_triggers_generated.txt
  events_template.txt    per-company invite events -> events/MNC_Events.txt
  Run:                   python _tools/companies/build_companies.py

Every company uses the same blocks. Per-sector data (sector index, depth divisor, seizure unit,
sector id) is in SECTORS below; per-company data is in companies.csv. Do not hand-edit the outputs.

Adding a company: add a row to companies.csv (key in lower_snake_case, sector one of
hydrocarbons / mining / agri / manufacturing / electronics, the next free CWIC_MNC.1xxx invite event),
add its loc and Finance tab row, then run this script.

After building, check_unset.py fails the build if any company variable or flag is read
but never set anywhere in the mod (the bug class that left companies unable to invest).

Template syntax:
  #@each sector=<sector> ... #@end   repeat for every company of that sector (csv order)
  #@each all ... #@end               repeat for every company
  #@each keys=a,b ... #@end          repeat for listed company keys
  <corp> <Name> <sector> <invite_event> <index> <depth> <seize> <sector_id> <idx>
  <date_check> <bloc_check>          placeholders
"""
import csv, os, re, sys

import check_unset

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Cold War Iron Curtain')
OUTPUTS = [  # (template, generated file)
    ("templates.txt", os.path.join(MOD, "common/scripted_effects/CWIC_MNC_Generated_Effects.txt")),
    ("triggers_template.txt", os.path.join(MOD, "common/scripted_triggers/cwic_mnc_triggers_generated.txt")),
    ("events_template.txt", os.path.join(MOD, "events/MNC_Events.txt")),
]
SECTORS = {  # sector: (market index variable, market depth divisor, seizure unit suffix, sector id)
    "hydrocarbons": ("CWIC_oil_output_index", 4, "HYDRO", 1),
    "mining": ("CWIC_mining_output_index", 3, "MINING", 2),
    "agri": ("CWIC_agriculture_output_index", 3, "AGRI", 3),
    "manufacturing": ("CWIC_manufacturing_index", 4, "MFG", 4),
    "electronics": ("CWIC_electronics_index", 4, "ELEC", 5),
}


def load():
    with open(os.path.join(HERE, "companies.csv"), encoding="utf-8-sig", newline="") as fh:
        rows = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
    errors = []
    keys, events = set(), set()
    for r in rows:
        if not re.fullmatch(r"[a-z0-9_]+", r["key"]) or r["key"] != r["key"].lower(): errors.append("%s: key must be lower_snake_case" % r["key"])
        if r["key"] in keys: errors.append("%s: duplicate key" % r["key"])
        if r["sector"] not in SECTORS: errors.append("%s: unknown sector '%s'" % (r["key"], r["sector"]))
        if r["invite_event"] in events: errors.append("%s: invite_event %s already used" % (r["key"], r["invite_event"]))
        if r.get("available_from") and not re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}", r["available_from"]):
            errors.append("%s: available_from must look like 1955.1.1" % r["key"])
        if r.get("any_bloc", "") not in ("", "yes"):
            errors.append("%s: any_bloc must be yes or empty" % r["key"])
        keys.add(r["key"]); events.add(r["invite_event"])
    return rows, errors


def placeholders(r, idx):
    index, depth, seize, sector_id = SECTORS[r["sector"]]
    return {
        "<corp>": r["key"], "<Name>": r["name"], "<sector>": r["sector"], "<invite_event>": r["invite_event"],
        "<index>": index, "<depth>": str(depth), "<seize>": seize, "<sector_id>": str(sector_id), "<idx>": str(idx),
        "<date_check>": "date > %s" % r["available_from"] if r.get("available_from") else "always = yes",
        "<bloc_check>": "always = yes" if r.get("any_bloc") == "yes" else "cwic_mnc_host_bloc_ok = yes",
    }


def expand(template, rows):
    out, block, sel = [], None, None
    for line in template.split("\n"):
        m = re.match(r"#@each (?:sector=(\w+)|keys=([a-z0-9_,]+)|all)\s*$", line)
        if m:
            block, sel = [], (set(m.group(2).split(",")) if m.group(2) else m.group(1))
            continue
        if line.strip() == "#@end":
            body = "\n".join(block)
            for idx, r in enumerate(rows):
                if sel is None or (r["key"] in sel if isinstance(sel, set) else r["sector"] == sel):
                    text = body
                    for key, value in placeholders(r, idx).items():
                        text = text.replace(key, value)
                    out.append(text)
            block = None
            continue
        (block if block is not None else out).append(line)
    if block is not None:
        raise SystemExit("templates.txt: #@each without #@end")
    return "\n".join(out)


def expected_definitions(tname, row):
    key, sector = row["key"], row["sector"]
    if tname == "templates.txt":
        return {f"cwic_country_add_profit_{key}", f"cwic_finalize_corp_{key}",
                f"cwic_corp_{key}_invest_presence_{sector}", f"cwic_mnc_nationalize_{key}_{sector}",
                f"cwic_corp_{key}_recalc_presence_total",
                f"cwic_action_invite_{key}_{sector}", f"cwic_action_concession_{key}_{sector}"}
    if tname == "triggers_template.txt":
        return {f"cwic_mnc_{key}_{sector}_can_grow", f"cwic_mnc_{key}_{sector}_host_ok",
                f"cwic_mnc_pick_invite_{key}_{sector}_ok", f"cwic_mnc_pick_concession_{key}_{sector}_ok"}
    return set()


def main():
    rows, errors = load()
    for e in errors:
        print("ERROR:", e)
    if errors:
        sys.exit(1)
    for tname, out in OUTPUTS:
        text = "# GENERATED by _tools/companies/build_companies.py from companies.csv + %s - do not edit by hand.\n\n" % tname
        text += expand(open(os.path.join(HERE, tname), encoding="utf-8").read(), rows)
        leftover = sorted(set(re.findall(r"<[a-z_A-Z]+>", re.sub(r"#[^\n]*", "", text))))
        if leftover:
            sys.exit(f"{tname}: unknown placeholders {leftover}")
        definitions = re.findall(r"(?m)^([A-Za-z0-9_]+)\s*=\s*\{", text)
        if tname == "events_template.txt":
            definitions = re.findall(r"(?m)^\tid = (\S+)", text)
            expected = {row["invite_event"] for row in rows}
        else:
            expected = set().union(*(expected_definitions(tname, row) for row in rows))
        missing = expected - set(definitions)
        duplicates = {key for key in definitions if definitions.count(key) > 1}
        if missing or duplicates:
            sys.exit(f"{tname}: missing={sorted(missing)}, duplicates={sorted(duplicates)}")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    per_sector = {s: sum(r["sector"] == s for r in rows) for s in SECTORS}
    print("%d companies built %s" % (len(rows), per_sector))
    check_unset.main()


if __name__ == "__main__":
    main()
