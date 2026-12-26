"""Stage 7. Presidential variants, annual Attention and vote hooks."""
import re
import congress
from script import (ENABLED, HIST, METERS, PREFIX, Script, add, block, call, check, clamp, flag,
                    load, no, read, replace_once, unique, var, when)

EVENTS = f"events/{PREFIX}events.txt"
ACTIVE = congress.ACTIVE


def presidents(s, data):
    for party, ideology in data["parties"].items():
        s.trigger("USA_sv_president_" + party, "has_government = " + ideology)
    for leader, names in data["leaders"].items():
        s.trigger("USA_sv_president_" + leader, block("OR", *[
            'has_country_leader = { name = "' + name + '" ruling_only = yes }' for name in names]))
    pages = data["pages"]
    unique(pages, "key", 21)
    events = read(EVENTS)
    for row in pages:
        key = row["key"]
        name = "USA_sv_ext_" + key
        choices = []
        if "leader" in row:
            if row["leader"] not in data["leaders"]:
                raise ValueError("Unknown leader for " + key)
            choices.append((call("USA_sv_president_" + row["leader"]), s.label(name + "_named", row["named"])))
        for party in data["parties"]:
            choices.append((call("USA_sv_president_" + party), s.label(name + "_" + party, row[party])))
        s.selector(name + "_context", choices, s.label(name + "_outsider", row["outsider"]))
        if key.startswith("sd"):
            original = "USA_SV." + key[2:] + ".d"
            context = s.label(name + "_desc", "$" + original + "$\\n\\n[" + name + "_context]")
            events = replace_once(events, "desc = " + original + "\n", "desc = " + context + "\n")
    # Nonhistorical antitrust judgements. Keep the historical first answer at 100 and alternatives at zero.
    # party -> preferred answer, keyed by the event rather than by display order.
    for n, (dem, rep, bloc, industry) in {
        2: ("b", "a", "bell", "c"), 4: ("a", "b", "ibm", "b"),
        5: ("b", "a", "ibm", "a"), 6: ("a", "b", "bell", "b"),
        7: ("b", "a", "bell", "c"), 10: ("b", "a", "ms", "c"),
        11: ("a", "b", "ms", "b"), 12: ("b", "a", "ms", "c")
    }.items():
        for letter in ("a", "b", "c"):
            ref = f"USA_SV.{n}.{letter}"
            if "\t\tname = " + ref + "\n" not in events:
                if letter in (dem, rep, industry):
                    raise ValueError("Missing option " + ref)
                continue
            base = 100 if letter == "a" else 0
            rules = [(40 if base else 15, "always = yes")]
            if letter == dem:
                rules.append((55, call("USA_sv_president_democrat")))
            if letter == rep:
                rules.append((55, call("USA_sv_president_republican")))
            if letter == industry:
                rules.append((45, call("USA_sv_ext_allied_" + bloc)))
            weights = [f"base = {base}"] + [
                "modifier = { add = " + str(amount - base if i == 0 else amount) + " " + no(HIST) + " " + cond + " }"
                for i, (amount, cond) in enumerate(rules)]
            pattern = rf"(?m)(^\t\tname = {re.escape(ref)}\n(?:\t\thidden_effect = [^\n]*\n)?)\t\tai_chance = \{{ base = {base} \}}$"
            events, count = re.subn(pattern, lambda m: m[1] + "\t\t" + block("ai_chance", *weights).replace("\n", "\n\t\t"), events)
            if count != 1:
                raise ValueError("Review current ai_chance for " + ref)
    return events


def policy(s):
    # Expose the adjustment before the agencies exist. Charge it exactly once after their annual grant.
    s.effect("USA_sv_president_attention", when(ACTIVE,
        var("USA_sv_ext_attention_delta", 0),
        when("OR = { USA_sv_president_kennedy = yes USA_sv_president_johnson = yes } " + check("USA_sv_apollo_active", "=", 1),
             add("USA_sv_ext_attention_delta", 1)),
        when(call("USA_sv_president_clinton"), add("USA_sv_ext_attention_delta", 1)),
        when("has_war = yes", add("USA_sv_ext_attention_delta", -1)),
        when("has_variable = USA_sv_attention " + no(check("USA_sv_ext_attention_year", "=", "global.year")),
             add("USA_sv_attention", "USA_sv_ext_attention_delta"),
             "clamp_variable = { var = USA_sv_attention min = 0 }",
             var("USA_sv_ext_attention_year", "global.year"))))
    s.effect("USA_sv_ext_policy", *[var("USA_sv_policy_" + m, 0) for m in METERS],
             when(check("americanImm", ">", 0.10), add("USA_sv_policy_talent", 1)),
             when(check("americanImm", ">", 0.15), add("USA_sv_policy_talent", 1)),
             when("date > 1957.10.3 " + check("space_level_value", ">", 9), add("USA_sv_policy_demand", 1)),
             when("date > 1983.3.22 date < 1993.5.14 " + check("sdiProgress", ">", 0), add("USA_sv_policy_demand", 1)))
    # Congress applies its own +/-4. Only new board outcomes move the mandate here.
    s.effect("USA_sv_ext_mandate", when(ACTIVE + " date > 1989.12.31 " + flag("USA90_initialized"),
             add("USA_90S_PUBLIC_MANDATE", "USA_sv_ext_verdict"), call("USA90_clamp_variables"),
             call("USA90_update_state_ideas")))


def generate():
    bills, data = load("bills"), load("presidents")
    s = Script("washington")
    init, tick = congress.setup(s, bills)
    integrations = congress.attach(s, bills)
    integrations[EVENTS] = presidents(s, data)
    policy(s)
    # Mark pages seen before this campaign without changing mandate or granting points again.
    for key in [r["key"] for r in data["pages"]]:
        showdown = key.startswith("sd")
        value = "USA_sv_ans_" + key[2:] if showdown else "USA_sv_ext_crisis_" + key
        seen = "USA_sv_ext_seen_" + key
        init.append(when(check(value, ">", 0), "set_country_flag = " + seen))
        actions = ["set_country_flag = " + seen, var("USA_sv_ext_verdict", 1, "set_temp"),
                   when(check(value, ">", 1), var("USA_sv_ext_verdict", -1, "set_temp"))]
        if not showdown and key in ("eight", "browsers"):
            outcome = "USA_sv_ext_eight_left" if key == "eight" else "USA_sv_ext_browser_lost"
            actions.append(when(check(value, "=", 2), "set_country_flag = " + outcome))
        # Pre-1990 disputes have no effect on the later mandate.
        if not showdown or int(key[2:]) >= 10:
            actions.append(call("USA_sv_ext_mandate"))
        tick.append(when(no(flag(seen)) + " " + check(value, ">", 0), *actions))
    s.effect("USA_sv_washington_init", when(ENABLED + " " + no(flag("USA_sv_washington_ready")),
             "set_country_flag = USA_sv_washington_ready", *init))
    s.effect("USA_sv_washington_monthly", when(ACTIVE, call("USA_sv_ext_policy"), *tick))
    return s.files(), integrations
