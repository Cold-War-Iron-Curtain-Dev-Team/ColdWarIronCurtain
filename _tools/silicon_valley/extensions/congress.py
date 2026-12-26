"""Stage 7. Integrate at the vote boundaries, including bills with no permanent idea."""
import re
from script import (BLOCS, ENABLED, METERS, PATHS, add, block, call, check, clamp, flag, no,
                    read, replace_once, since, unique, var, when)

HOUSE = "common/decisions/US_HOUSE.txt"
QUEUE = "common/scripted_effects/USA_congress_bill_queue.txt"
TOKENS = "common/synchronized_dynamic_tokens/CWIC_US_Congress.txt"
ACTIVE = ENABLED + " date < 2005.1.1"
PRESSURE = call("USA_sv_bill_pressure")
RECORD = call("USA_sv_record_bill_result")


def decision(s, bill, eligibility):
    token, law = bill["token"], bill["law"]
    short, summary = "USA_CONGRESS_SHORT_" + token, "USA_CONGRESS_EFFECTS_" + token
    s.label(token, law["title"])
    s.label(short, law["short"])
    text = law["description"] + " Passage raises the " + bill["meter"].title() + " target by 1. Defeat lowers it by 1."
    s.label(summary, text)
    s.label(token + "_desc", text)
    start = block("hidden_effect",
                  var("usa_current_legislation", "token:" + token),
                  var("usa_current_legislation_short", "token:" + short),
                  var("usa_current_bill_effects", "token:" + summary),
                  var("usa_vote_house_required", 217), var("usa_vote_senate_required", 0),
                  var("bipartisan_value", 0.55), PRESSURE, call("bipartisan_house_calc"),
                  call("senate_normal_dem_support"), call("senate_gop_liberal_support"),
                  call("senate_dixiecrat_dem_support"), call("USA_begin_congress_vote"))
    finish = block("hidden_effect", call("USA_record_congress_vote"), RECORD,
                   when(check("usa_last_bill_result", "=", 1), "country_event = { id = us_congress.100 }"),
                   block("else", "country_event = { id = parliament.1 }"), call("USA_finish_congress_vote"))
    return "# " + law["source"] + "\n" + block(token, "allowed = { tag = USA }",
        block("visible", block("OR", "has_decision = " + token, block("AND", eligibility))),
        "available = { USA_congress_can_start_bill_manually = yes }",
        "ai_will_do = { factor = 0 }", "fire_only_once = yes", "days_remove = 50",
        block("complete_effect", start),
        block("remove_effect", "custom_effect_tooltip = USA_CONGRESS_DECISION_VOTE_TT",
              "custom_effect_tooltip = " + summary, finish))


def attach(s, bills):
    """Retain the upstream queue order and match each decision by its unique whole key."""
    house, queue, tokens = read(HOUSE), read(QUEUE), read(TOKENS)
    if PRESSURE in house or RECORD in house:
        raise ValueError("Tech hooks already present in the House file")
    for b in bills:
        token = b["token"]
        if "law" not in b:
            pattern = rf"(?ms)^\t{re.escape(token)} = \{{\n.*?^\t\}}$"
            matches = re.findall(pattern, house)
            if len(matches) != 1:
                raise ValueError("Missing or ambiguous bill " + token)
            original = matches[0]
            calc, record = call("bipartisan_house_calc"), call("USA_record_congress_vote")
            amended = replace_once(original, calc, PRESSURE + "\n\t\t\t\t" + calc)
            amended = replace_once(amended, record, record + "\n\t\t\t\t" + RECORD)
            house = replace_once(house, original, amended)
            continue
        if token in tokens or token in house or token in queue:
            raise ValueError("New technology bill already present " + token)
        eligible = ("has_country_flag = " + token + "_vote USA_sv_enabled_trigger = yes "
                    "NOT = { is_in_array = { array = usa_introduced_congress_bills value = token:" + token + " } }")
        entry = decision(s, b, eligible)
        if not house.rstrip().endswith("\n}") or not queue.rstrip().endswith("\n\t}\n}"):
            raise ValueError("Congress file structure changed")
        house = house.rstrip()[:-1] + "\t" + entry.replace("\n", "\n\t") + "\n}\n"
        queue = (queue.rstrip()[:-3].rstrip() + "\n\t\telse_if = { limit = { " + eligible +
                 " } activate_decision = " + token + " }\n\t}\n}\n")
        tokens = tokens.rstrip() + "\n" + token + "\nUSA_CONGRESS_SHORT_" + token + "\nUSA_CONGRESS_EFFECTS_" + token + "\n"
    return {HOUSE: house, QUEUE: queue, TOKENS: tokens}


def setup(s, bills):
    unique(bills, "token", 19)
    unique(bills, "id", 19)
    init, monthly, starts, ends = [], [], [], []
    labels = ["Not introduced", "Waiting for the floor", "Before Congress", "Passed", "Defeated",
              "Earlier vote, result unknown"]
    for i, label in enumerate(labels):
        s.label(f"USA_sv_ext_vote_{i}", label)
    original_queue = read(QUEUE)
    for b in bills:
        key, token, blocs = b["id"], b["token"], b["blocs"]
        if set(blocs) - set(BLOCS) or b["meter"] not in METERS or b["path"] not in PATHS:
            raise ValueError(key)
        base = "USA_sv_ext_law_" + key
        introduced = "is_in_array = { array = usa_introduced_congress_bills value = token:" + token + " }"
        voting = flag("law_passing") + " " + check("usa_current_legislation", "=", "token:" + token)
        passed, failed = flag(base + "_passed"), flag(base + "_failed")
        if "law" in b:
            pending = flag(token + "_vote")
            monthly.append("# Enactment date used as the queue opening, not a guaranteed outcome. " + b["law"]["source"])
            monthly.append(when(since(b["law"]["date"]) + " " + no(introduced) + " " + no(pending),
                                "set_country_flag = " + token + "_vote"))
        else:
            match = re.findall(r"limit = \{ (.*?) NOT = \{ is_in_array = \{ array = usa_introduced_congress_bills value = token:" +
                               re.escape(token) + r" \} \} \} activate_decision = " + re.escape(token) + r" \}", original_queue)
            if len(match) != 1:
                raise ValueError("Expected one pending condition for " + token)
            pending = match[0]
        # Use direct bookmark evidence only on its start day. Never infer a lost vote from an expired idea.
        evidence = []
        if b.get("before_1980"):
            evidence.append("AND = { cwic_started_from_1980_bookmark = yes date < 1980.1.2 " + no(introduced) + " }")
        if "idea" in b:
            evidence.append("has_idea = " + b["idea"])
        if evidence:
            init.append(when("OR = { " + " ".join(evidence) + " } " + no(failed) + " " + no("AND = { " + voting + " }"),
                             "set_country_flag = " + base + "_passed"))
        s.selector(base + "_state", [(voting, "USA_sv_ext_vote_2"), (passed, "USA_sv_ext_vote_3"),
                                     (failed, "USA_sv_ext_vote_4"), (introduced, "USA_sv_ext_vote_5"),
                                     (pending, "USA_sv_ext_vote_1")], "USA_sv_ext_vote_0")
        changes = []
        for bloc in blocs:
            changes += [when(call("USA_sv_ext_allied_" + bloc), add("bipartisan_value", 0.02)),
                        when(call("USA_sv_ext_hostile_" + bloc), add("bipartisan_value", -0.02))]
        starts.append(when(check("usa_current_legislation", "=", "token:" + token), *changes))
        ends.append(when(check("usa_last_bill", "=", "token:" + token) + " " + no(passed) + " " + no(failed),
                         when(check("usa_last_bill_result", "=", 1), "set_country_flag = " + base + "_passed",
                              add("USA_sv_laws_" + b["meter"], 1), add("USA_sv_ext_path_" + b["path"], 1)),
                         when(check("usa_last_bill_result", "=", 2), "set_country_flag = " + base + "_failed",
                              add("USA_sv_laws_" + b["meter"], -1), add("USA_sv_ext_path_rust", 1), otherwise=True)))
    s.effect("USA_sv_bill_pressure", when(ACTIVE,
              *["clr_country_flag = USA_sv_ext_used_" + bloc for bloc in BLOCS], *starts, clamp("bipartisan_value", 0, 1)))
    s.effect("USA_sv_record_bill_result", when(ACTIVE + " " + flag("law_passing"), *ends))
    # The 1996 Act has a country event, separate from the deregulation vote.
    telecom = "USA90_telecom_act_passed"
    init.append(when(flag(telecom), "set_country_flag = USA_sv_ext_telecom_seen"))
    monthly.append(when(flag(telecom) + " " + no(flag("USA_sv_ext_telecom_seen")),
                        "set_country_flag = USA_sv_ext_telecom_seen", add("USA_sv_laws_openness", 1),
                        add("USA_sv_ext_path_open", 1)))
    lobbying(s, bills)
    return init, monthly


def lobbying(s, bills):
    clicks = []
    for number, bloc in enumerate(BLOCS, 1):
        trigger = "USA_sv_can_call_" + bloc
        used = "USA_sv_ext_used_" + bloc
        stake = [check("usa_current_legislation", "=", "token:" + b["token"]) for b in bills if bloc in b["blocs"]]
        s.trigger(trigger, ACTIVE, "is_ai = no", flag("law_passing"),
                  call("USA_congress_house_support_needed"), no(flag(used)),
                  call("USA_sv_ext_allied_" + bloc), block("OR", *stake))
        clicks.append(when(check("USA_sv_ext_caller", "=", number) + " " + call(trigger),
                           "set_country_flag = " + used, add("USA_sv_stand_" + bloc, -15), call("USA_sv_bloc_states"),
                           add("supseat", 22), clamp("supseat", 0, "US_HOUSE_SIZE"),
                           call("USA_refresh_congress_vote_totals")))
        s.effect("USA_sv_call_" + bloc, var("USA_sv_ext_caller", number, "set_temp"), call("USA_sv_call_in_favour"))
        s.selector("USA_sv_favour_" + bloc, [(call(trigger), "USA_sv_ext_favour_available"),
                    (flag(used) + " " + flag("law_passing"), "USA_sv_ext_favour_used")], "USA_sv_ext_favour_unavailable")
    s.effect("USA_sv_call_in_favour", *clicks)
    s.label("USA_sv_ext_favour_available", "Call in a favour. Gain up to 22 House votes for 15 Standing.")
    s.label("USA_sv_ext_favour_used", "This bloc has already lobbied on this bill.")
    s.label("USA_sv_ext_favour_unavailable", "Requires an allied bloc with a stake in a technology bill that still needs House votes.")
