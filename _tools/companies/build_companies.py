#!/usr/bin/env python3
"""
CWIC companies (MNC): build + check.

  companies.csv          one row per company: key, name, sector, invite_event,
                         available_from (yyyy.m.d, optional), any_bloc (yes = state-owned, skips the bloc check),
                         home (tag that gets its profits; A|B = first that exists, A<1980.1.1|B = A before that date)
  seed_1980.csv          companies in each country at the 1980 start -> common/scripted_effects/CWIC_MNC_Seed_1980_Presence.txt
  templates.txt          per-company effects    -> common/scripted_effects/CWIC_MNC_Generated_Effects.txt
  triggers_template.txt  per-company triggers   -> common/scripted_triggers/cwic_mnc_triggers_generated.txt
  events_template.txt    per-company invite events -> events/MNC_Events.txt
  Run:                   python _tools/companies/build_companies.py

Every company uses the same blocks. Per-company data is in companies.csv; what a branch earns is in
IC_Ownership_Effects.txt. Do not hand-edit the outputs.

Adding a company: add a row to companies.csv (key in lower_snake_case, sector one of
hydrocarbons / mining / agri / manufacturing / electronics, the next free CWIC_MNC.1xxx invite event),
add its loc and Finance tab row, then run this script.

After building, check_unset.py fails the build if any company variable or flag is read
but never set anywhere in the mod (the bug class that left companies unable to invest).

Template syntax:
  #@each sector=<sector> ... #@end   repeat for every company of that sector (csv order)
  #@each all ... #@end               repeat for every company
  #@each keys=a,b ... #@end          repeat for listed company keys
  <corp> <Name> <sector> <invite_event> <sector_id> <k> <idx>
  <home> <home_pay>                  is this country its home; send temp cwic_ow_a home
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
SECTORS = {"hydrocarbons": 1, "mining": 2, "agri": 3, "manufacturing": 4, "electronics": 5}  # sector: sector id; <k> is one less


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
        if not re.fullmatch(r"[A-Z0-9]{3}(<\d{4}\.\d{1,2}\.\d{1,2})?(\|[A-Z0-9]{3})*", r.get("home", "")):
            errors.append("%s: home must look like USA, WGR|GER or USA<1980.1.1|SAU" % r["key"])
        keys.add(r["key"]); events.add(r["invite_event"])
    return rows, errors


def homes(r):
    """[(tag, last date or None)] in order of preference."""
    return [tuple((part.split("<") + [None])[:2]) for part in r["home"].split("|")]


def home_trigger(r):
    rows = ["AND = { tag = %s date < %s }" % (t, d) if d else "tag = %s" % t for t, d in homes(r)]
    first = homes(r)[0][1]
    if first:
        rows[1:] = ["AND = { %s date > %s }" % (row, first) for row in rows[1:]]
    return "OR = { %s }" % " ".join(rows)


def home_pay(r):
    out = []
    for t, d in homes(r):
        out.append("%s = { limit = { country_exists = %s%s } %s = { add_to_variable = { cwic_own_in = cwic_ow_a } } }"
                   % ("else_if" if out else "if", t, " date < %s" % d if d else "", t))
    return " ".join(out)


def placeholders(r, idx):
    sector_id = SECTORS[r["sector"]]
    return {
        "<corp>": r["key"], "<Name>": r["name"], "<sector>": r["sector"], "<invite_event>": r["invite_event"],
        "<sector_id>": str(sector_id), "<k>": str(sector_id - 1), "<idx>": str(idx),
        "<home>": home_trigger(r), "<home_pay>": home_pay(r),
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
        return {f"cwic_finalize_corp_{key}",
                f"cwic_corp_{key}_invest_presence_{sector}", f"cwic_mnc_nationalize_{key}_{sector}",
                f"cwic_own_take_{key}",
                f"cwic_action_invite_{key}_{sector}", f"cwic_action_concession_{key}_{sector}"}
    if tname == "triggers_template.txt":
        return {f"cwic_mnc_home_{key}", f"cwic_mnc_{key}_{sector}_can_grow", f"cwic_mnc_{key}_{sector}_host_ok",
                f"cwic_mnc_pick_invite_{key}_{sector}_ok", f"cwic_mnc_pick_concession_{key}_{sector}_ok"}
    return set()


def write_seed_1980(rows):
    sectors = {r["key"]: r["sector"] for r in rows}
    with open(os.path.join(HERE, "seed_1980.csv"), encoding="utf-8", newline="") as fh:
        hosts = list(csv.DictReader(fh))
    text = "# GENERATED by _tools/companies/build_companies.py from seed_1980.csv - do not edit by hand.\n\n"
    text += "# Country scope, once at a 1980 start: the companies working there, 1 to 5.\ncwic_seed_mnc_1980_presence = {\n"
    for n, host in enumerate(hosts):
        text += "\t%s = {\n\t\tlimit = { tag = %s }\n" % ("else_if" if n else "if", host["host"])
        for item in host["presences"].split():
            key, level = item[:-1], item[-1]
            if key not in sectors or level not in "12345":
                sys.exit("seed_1980.csv: %s: bad entry %s" % (host["host"], item))
            text += "\t\tset_variable = { corp_%s_presence_%s = %s }\n" % (key, sectors[key], level)
        text += "\t}\n"
    text += "\tcwic_mnc_apply_sector_presence_effects_country = yes\n\tcwic_mnc_apply_elite_capture_effects_country = yes\n}\n"
    with open(os.path.join(MOD, "common/scripted_effects/CWIC_MNC_Seed_1980_Presence.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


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
    write_seed_1980(rows)
    per_sector = {s: sum(r["sector"] == s for r in rows) for s in SECTORS}
    print("%d companies built %s" % (len(rows), per_sector))
    check_unset.main()


if __name__ == "__main__":
    main()
