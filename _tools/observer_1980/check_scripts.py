"""Check campaign routing, event references, rule choices, writing and historical branch weights."""
from pathlib import Path
from collections import Counter
from datetime import date
from decimal import Decimal
import re
import sys

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "Cold War Iron Curtain"
sys.path.insert(0, str(HERE.parent / "bug_crawl"))
from xref_check import parse, read_text

REPUBLICS = set("ARM AZR BLR EST GEO KAZ KYR LAT LIT MOL RUS TAJ TMS UKR UZB".split())

def date_bounds(guard):
    lower, upper = [], []
    for child in guard.children:
        if child.key == "date" and child.op == "<":
            upper.append(date(*map(int, child.value.split("."))))
        if child.key == "NOT" and len(child.children) == 1:
            bound = child.get("date")
            if bound and bound.op == "<":
                lower.append(date(*map(int, bound.value.split("."))))
    return lower, upper


def check_uav_roles(script, require):
    # AI air-wing creation needs a default equipment role that can resolve
    # to the matching sub-unit. A mission or an allowed type alone won't do.
    units = script(MOD/"common/units/air.txt").get("sub_units")
    equipment = script(MOD/"common/units/equipment/uav.txt").get("equipments")
    techs = script(MOD/"common/technologies/helicopter.txt").get("technologies")

    def values(field):
        if field is None:
            return set()
        if field.value:
            return {field.value.lower()}
        return {item.value.lower() for item in field.children if item.value}

    for family in ("naval_uav", "cas_uav"):
        unit = units.get(family)
        key = family + "_equipment"
        base = equipment.get(key)
        if not (unit and unit.get("need") and unit.get("need").get(key)
                and base and base.scalar("is_archetype") == "yes"):
            require(False, f"{family} must have a unit requiring {key} and a matching archetype")
            continue
        for generation in (1, 2, 3):
            tech = techs.get(f"{family}_{generation}")
            model = f"{key}_{generation}"
            variant = equipment.get(model)
            require(tech and model in values(tech.get("enable_equipments")), f"Missing unlock for {model}")
            if not variant or variant.scalar("archetype") != key:
                require(False, f"{model} must inherit {key}")
                continue
            default = values(variant.get("type") or base.get("type"))
            allowed = values(variant.get("allowed_types") or base.get("allowed_types"))
            roles = values(unit.get("type"))
            require(default & allowed & roles, f"{model} has no shared default, allowed and unit role for {family}")


def main():
    errors = []
    total = Counter()

    def require(condition, message):
        if not condition:
            errors.append(message)

    def script(path):
        root, problems = parse(read_text(path))
        errors.extend(f"{path.name}:{line} {description}" for line, description in problems)
        return root

    check_uav_roles(script, require)

    loc_path = MOD / "localisation/english/CWIC_1980_campaign_l_english.yml"
    require(loc_path.read_bytes().startswith(b"\xef\xbb\xbf"), "English localisation is missing its UTF-8 BOM")
    loc = {}
    for line in read_text(loc_path).splitlines()[1:]:
        hit = re.fullmatch(r'\s+([^:\s]+):\d*\s+"(.+)"\s*', line)
        if not hit:
            errors.append(f"Malformed or empty localisation: {line[:90]}")
            continue
        key, value = hit.groups()
        require(key not in loc, f"Duplicate localisation {key}")
        loc[key] = value

    rules = {}
    for rule in script(MOD / "common/game_rules/CWIC_1980_campaign.txt").children:
        options = [o for o in rule.children if o.key in ("default","option")]
        names = [o.scalar("name") for o in options]
        require(len(rule.getall("default")) == 1 and names[0] == "DEFAULT", f"Invalid default for {rule.key}")
        require(len(set(names)) == len(names), f"Duplicate choices in {rule.key}")
        rules[rule.key] = set(names)
        for key in [rule.scalar("name"),rule.scalar("group")]+[o.scalar(k) for o in options for k in ("text","desc")]:
            require(key in loc, f"Missing game-rule writing {key}")
    preset = script(HERE / "1980 historical.txt").get("game_rules")
    require(preset.scalar("CWIC_1980_CAMPAIGN") == "HISTORICAL", "Preset does not select historical outcomes")
    require({n.key for n in preset.children} == set(rules), "Preset does not cover every campaign rule")
    for entry in preset.children:
        require(entry.value in rules.get(entry.key,set()),f"Unknown preset option {entry.key} {entry.value}")

    paths = sorted((MOD/"events").glob("cwic80_*.txt"))
    call_ids = set()
    campaign_dependencies = set()
    external_calls = set()
    declared = set()
    graphics = set()
    for file in (MOD/"interface").rglob("*.gfx"):
        graphics.update(re.findall(r'\bname\s*=\s*"?(GFX_[^\s"}]+)',read_text(file),re.I))
    def inspect_rules(node):
        for test in node.iter():
            if test.key == "has_game_rule" and (test.scalar("rule") or "").startswith("CWIC_1980_"):
                require(test.scalar("option") in rules.get(test.scalar("rule"),set()), f"Unbound game rule on line {test.line}: {test.scalar('rule')} {test.scalar('option')}")
            if test.key in ("country_event","news_event"):
                called = test.value or test.scalar("id")
                if called:
                    if called.startswith("cwic80_"):
                        call_ids.add(called)
                    else:
                        external_calls.add(called)
            if test.key and test.key.startswith("cwic80_") and test.value == "yes":
                campaign_dependencies.add(test.key)
            if test.key == "create_country_leader" and test.scalar("picture"):
                pic = test.scalar("picture")
                require(pic in graphics or (MOD/pic).is_file(), f"Missing leader portrait {pic}")

    for path in paths:
        root = script(path)
        namespaces = {x.value for x in root.getall("add_namespace")}
        for event in root.getall("country_event")+root.getall("news_event"):
            eid = event.scalar("id")
            require(eid.rsplit(".",1)[0] in namespaces and eid not in declared, f"Invalid event ID {eid}")
            declared.add(eid)
            require(event.scalar("is_triggered_only")=="yes",f"Unscheduled event source {eid}")
            require(event.scalar("picture") in graphics,f"Missing picture {eid} {event.scalar('picture')}")
            for key in [event.scalar("title"),event.scalar("desc")]+[o.scalar("name") for o in event.getall("option")]:
                require(key in loc, f"Missing event writing {eid} {key}")
            for option in event.getall("option"):
                require(len(option.getall("ai_chance"))==1,f"Missing or duplicate AI weight in {eid}")
            inspect_rules(event)

    hooks = script(MOD/"common/on_actions/CWIC_1980_campaign.txt").get("on_actions")
    effects = {}
    for p in sorted((MOD/"common/scripted_effects").glob("CWIC_1980_*.txt")):
        for effect in script(p).children:
            require(effect.key not in effects,f"Duplicate scripted effect {effect.key}")
            effects[effect.key] = effect
            inspect_rules(effect)
    seen_calls = Counter()
    calendar = {}
    for hook in hooks.children:
        tag = hook.key.removeprefix("on_daily_")
        entry = hook.get("effect").get("if")
        name = f"cwic80_calendar_{tag}"
        require(entry.get("limit").scalar("cwic_started_from_1980_bookmark")=="yes",f"Unscoped hook for {tag}")
        require(entry.scalar(name)=="yes" and name in effects,f"Missing {name}")
        if name not in effects:
            continue
        for item in effects[name].iter():
            if item.key == "set_country_flag" and item.value.startswith("cwic80_seen_"):
                guard = item.parent.get("limit")
                require(any(n.key=="has_country_flag" and n.value==item.value and n.parent.key=="NOT" for n in guard.iter()), f"Missing replay guard for {tag} {item.value}")
                bounds = [(n.value,n.parent.key) for n in guard.iter() if n.key=="date" and n.op=="<"]
                require(any(p=="NOT" for _,p in bounds) and any(p=="limit" for _,p in bounds), f"Unbounded date for {tag} {item.value}")
                # Intersect all enclosing calendar windows. Crossing New Year's Eve
                # used to make events unreachable when their outer year was wrong.
                lower, upper = [], []
                for ancestor in item.ancestors():
                    if ancestor.key == "if":
                        lo, hi = date_bounds(ancestor.get("limit"))
                        lower.extend(lo)
                        upper.extend(hi)
                if lower and upper:
                    require(max(lower) < min(upper), f"Empty calendar window for {tag} {item.value}")
                    calendar[tag,item.value.removeprefix("cwic80_seen_")] = max(lower)
                seen_calls[(tag,item.value)] += 1
    for tag, schedule in {
        "SOV": {"succession_4":"1982-11-12","succession_6":"1984-02-13","succession_7":"1985-03-11",
                "accident":"1986-04-26","evacuation":"1986-04-27","bulletin":"1986-04-28",
                "union_referendum":"1991-03-17","rsfsr_president":"1991-06-12","august":"1991-08-19",
                "resignation":"1991-12-25","settlement":"1991-12-26"},
        "RUS": {"rsfsr_oath":"1991-07-10","runoff":"1996-07-03","inauguration_1996":"1996-08-09",
                "security_service_4":"1998-07-25","premier":"1999-08-09","duma_confirmation":"1999-08-16",
                "handover":"1999-12-31","election_2000":"2000-03-26","inauguration":"2000-05-07",
                "election_2004":"2004-03-14","inauguration_2004":"2004-05-07"},
    }.items():
        for action, expected in schedule.items():
            require(calendar.get((tag,action)) == date.fromisoformat(expected),f"Incorrect start date for {tag} {action}")
    require(all(count==1 for count in seen_calls.values()),"Duplicate once-only country event")
    require(all("cwic80_seat_"+t in effects and "cwic80_free_"+t in effects for t in REPUBLICS),"Missing republican administration or independence effect")
    settlement = effects["cwic80_settle_union"]
    shares = {}
    for step in settlement.iter():
        if step.key != "multiply_variable" or not step.scalar("global.cwic80_share"):
            continue
        recipients = [n.key for n in step.parent.children if n.key in REPUBLICS and n.get("add_to_variable")
                      and n.get("add_to_variable").scalar("currentMoney") == "global.cwic80_share"]
        require(len(recipients) == 1, f"Missing recipient for the treasury share on line {step.line}")
        if len(recipients) != 1:
            continue
        tag = recipients[0]
        require(tag not in shares, f"Duplicate transfer to {tag}")
        shares[tag] = Decimal(step.scalar("global.cwic80_share"))
        debits = step.parent.getall("subtract_from_variable")
        require(len(debits) == 1 and debits[0].scalar("global.cwic80_union_balance") == "global.cwic80_share",
                f"Treasury credit to {tag} has no matching debit")
        require(step.parent.get("limit").get(tag).scalar("has_country_flag") == "cwic80_sovereignty",
                f"Treasury payment to {tag} ignores republican participation")
    require(shares.keys() == REPUBLICS - {"RUS"} and all(x > 0 for x in shares.values()) and sum(shares.values()) < 1,
            "Inconsistent Soviet treasury split")
    handover = effects["cwic80_transfer_union_assets"].get("if")
    require(handover.get("limit").get("NOT").scalar("has_global_flag") == "Soviet_Dissolution",
            "The Soviet asset handover can run twice")
    require(handover.get("RUS").get("add_to_variable").scalar("currentMoney") == "global.cwic80_union_balance",
            "Missing Russian remainder after republican payments")
    require(all(e in declared for e in call_ids),f"Unknown events {sorted(call_ids-declared)}")
    union = script(MOD/"common/decisions/CWIC_1980_union.txt").get("cwic80_republics")
    require({c.key.removeprefix("cwic80_follow_") for c in union.children if c.key.startswith("cwic80_follow_")}==REPUBLICS,"Missing playable republican handoff")
    inspect_rules(union)
    require(not (declared-call_ids),f"Events without a campaign caller {sorted(declared-call_ids)}")
    legacy_ids = set()
    for file in (MOD/"events").glob("*.txt"):
        legacy_ids.update(re.findall(r"(?m)^\s*id\s*=\s*([\w.]+)",read_text(file)))
    require(not (external_calls-legacy_ids),f"Unknown legacy event calls {sorted(external_calls-legacy_ids)}")
    custom_triggers = {n.key for n in script(MOD/"common/scripted_triggers/CWIC_1980_campaign.txt").children}
    unknown = campaign_dependencies - effects.keys() - custom_triggers
    require(not unknown,f"Undefined campaign triggers or effects {sorted(unknown)}")
    tree = script(MOD/"common/national_focus/CWIC_Russia_mandate.txt").get("focus_tree")
    focus_ids = {f.scalar("id") for f in tree.getall("focus")}
    for focus in tree.getall("focus"):
        key = focus.scalar("id")
        require(key in loc and key+"_desc" in loc,f"Missing writing for {key}")
        for child in focus.iter():
            if child.key=="focus":
                require(child.value in focus_ids,f"Unknown mandate focus {child.value}")
    total.update(rules=len(rules),events=len(declared),scheduled=len(seen_calls),hooks=len(hooks.children),republics=len(REPUBLICS),mandate_focuses=len(focus_ids),localisation=len(loc))
    for issue in errors:
        print(issue)
    print(" ".join(f"{k}={v}" for k,v in total.items()), "errors="+str(len(errors)))
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())

