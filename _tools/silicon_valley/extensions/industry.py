"""Stage 5. People and company decisions, independent of the screen and the House."""
import arcs
from script import (BLOCS, ENABLED, HIST, METERS, PATHS, Script, add, block, call, check,
                    flag, load, no, picture, since, unique, var, when)

FALLBACK = "GFX_Comecon_leader_unknown"
READY = "has_variable = USA_sv_state_bell"
AFFILIATIONS = dict(bell="Bell System", valley="Silicon Valley", ms="Microsoft", ibm="IBM",
                    r128="Route 128", japan="Japan", justice="Department of Justice", arpa="ARPA")
STATUS = ("§gNot yet active§!", "§GActive§!", "§gNo longer in this role§!", "§RAt another firm§!",
          "§OFunding constrained§!", "Working at NeXT", "At Digital Equipment", "At Microsoft", "§ROffice unavailable§!")
APPLE = "has_global_flag = cwic_pc_timeline_apple_leap"
MACRO = "has_global_flag = cwic_pc_timeline_macrosoft"


# Points toward a path from the record's choice and from the other. What happened anyway tells nothing about where a
# different country is heading, so the record's choice adds none; otherwise every course would drift to The Open Valley.
PATH_POINTS = (0, 2)


def careers(s, people):
    for i, text in enumerate(STATUS):
        s.label(f"USA_sv_person_status_{i}", text)
    for key, text in AFFILIATIONS.items():
        s.label("USA_sv_employer_" + key, text)
    lines = [var("USA_sv_people_" + m, 0) for m in METERS]
    for p in people:
        key, meter = p["id"], p["meter"]
        if meter not in METERS or not p["source"].startswith("https://"):
            raise ValueError(key)
        base = "USA_sv_person_" + key
        status = base + "_status"
        lines.append("# " + p["name"] + " — " + p["source"])
        # Status is derived each month, so a change of employer never leaves a permanent modifier.
        cases, longer = [], arcs.longer(key)
        in_office = " date < " + p["until"] if not longer else f" OR = {{ date < {p['until']} {' '.join(longer)} }}"
        if key == "jobs":
            cases.append((since("1985.9.17") + " " + no(APPLE) +
                          " OR = { date < 1997.9.16 " + MACRO + " }", 5))
        elif key == "thacker":
            cases += [(since("1997.1.1"), 7), (since("1983.1.1"), 6)]
        elif key in ("moore", "noyce", "grove"):
            cases.append((since("1968.7.18") + " " + " ".join([check("USA_sv_capital", "<", 25), *arcs.secured(key)]) + in_office, 4))
        elif key == "debutts":
            cases.append((check("USA_sv_bell_status", "=", 2) + in_office, 8))
        elif key == "licklider":
            cases.append((flag("USA_sv_ext_law_arpa_failed") + in_office, 8))
        # Career endpoints are board windows, not necessarily retirements from paid employment.
        lines.extend([when("date < " + p["from"], var(status, 0)),
                      when(since("2005.1.1"), var(status, 2), otherwise=True)])
        for condition, code in cases:
            lines.append(when(condition, var(status, code), otherwise=True))
        lines.extend([when(" ".join([since(p["until"]), *map(no, longer)]), var(status, 2), otherwise=True),
                      block("else", var(status, 1), add("USA_sv_people_" + meter, 1))])
        if key == "thacker":
            lines += [when(check(status, "=", 6), add("USA_sv_people_talent", 1)),
                      when(check(status, "=", 7), add("USA_sv_people_ms", 1))]
        lines += arcs.gifts(key, meter)
        s.label(base + "_name", p["name"])
        s.label(base + "_agenda", p["agenda"])
        effect = "While active, raises the " + meter_label(meter) + " target by 1."
        if key == "thacker":
            effect += " At DEC this benefit goes to Talent, and at Microsoft to its Momentum."
        s.label(base + "_effect", effect)
        s.selector(base + "_state", [(check(status, "=", n), f"USA_sv_person_status_{n}")
                                     for n in range(1, len(STATUS))], "USA_sv_person_status_0")
        s.selector(base + "_portrait", [], p.get("portrait") or FALLBACK)
        employer = []
        if key == "thacker":
            employer = [(check(status, "=", 6), "USA_sv_employer_r128"),
                        (check(status, "=", 7), "USA_sv_employer_ms")]
        if key == "jobs":
            employer = [(check(status, "=", 5), s.label(base + "_next", "NeXT"))]
        s.selector(base + "_employer", employer, "USA_sv_employer_" + p["bloc"])
    s.effect("USA_sv_refresh_people", when(ENABLED, *lines))


def meter_label(meter):
    return {"ms": "Microsoft Momentum", "bell": "Bell Labs Momentum",
            "valley": "Silicon Valley Momentum"}.get(meter, meter.title())


def resolve(s, f, i):
    choice = f["choices"][i-1]
    bloc, key = f["bloc"], f["key"]
    if choice["path"] not in PATHS or choice["meter"] not in METERS:
        raise ValueError(key)
    name = f"USA_sv_resolve_{key}_{i}"
    value = "USA_sv_fork_" + key
    # The Share contribution enters the strength calculation before normalization, never raw Share.
    standing, strength = (3, 1) if i == 1 else (-3, 3)
    strength_var = "USA_sv_boff_ibm" if bloc == "ibm" else "USA_sv_firms_" + bloc
    s.effect(name, when(ENABLED + " " + check(value, "=", -1),
                        var(value, i), add("USA_sv_firms_" + choice["meter"], 2),
                        PATH_POINTS[i-1] and add("USA_sv_ext_path_" + choice["path"], PATH_POINTS[i-1]),
                        when(READY, add(strength_var, strength), add("USA_sv_stand_" + bloc, standing),
                             call("USA_sv_bloc_states"))))
    return call(name)


def decisions(s, forks):
    s.events.append("add_namespace = USA_SVF")
    seed, pulse = [], []
    for f in forks:
        key, owner = f["key"], f["bloc"]
        if owner not in BLOCS or f["metric"] not in METERS + ("ms_dom",):
            raise ValueError(key)
        value, event = "USA_sv_fork_" + key, "USA_SVF." + str(f["id"])
        action_a, action_b = (resolve(s, f, i) for i in (1, 2))
        # Carry enduring economic and forecast effects into a later bookmark. Old relations have cooled.
        strength_var = "USA_sv_boff_ibm" if owner == "ibm" else "USA_sv_firms_" + owner
        historical = f["choices"][0]
        seed.append(when("date > " + f["date"], var(value, 1),
                         add("USA_sv_firms_" + historical["meter"], 2), add(strength_var, 1)))
        threshold = check("USA_sv_" + f["metric"], "<", f["threshold"])
        weak = threshold if f["above_favors_record"] else no(threshold)
        alternative = block("30", "modifier = { factor = 4 " + weak + " }",
                            "modifier = { factor = 2 USA_sv_ext_hostile_" + owner + " = yes }", action_b)
        pulse += ["# " + f["note"] + " " + f["source"],
                  when(since(f["date"]) + " " + check(value, "=", 0),
                       var(value, -1),
                       when("is_ai = no USA_sv_ext_allied_" + owner + " = yes", "country_event = { id = " + event + " }"),
                       when("is_ai = yes " + HIST, action_a, otherwise=True),
                       block("else", block("random_list", block("70", action_a), alternative)))]
        s.label(event + ".t", f["title"])
        s.label(event + ".d", f["desc"])
        options = []
        for i, letter, action in [(0, "a", action_a), (1, "b", action_b)]:
            choice = f["choices"][i]
            loc = s.label(event + "." + letter, choice["text"])
            tip = s.label(loc + "_tt", "Raises the " + meter_label(choice["meter"]) +
                          " target by 2. " + AFFILIATIONS[owner] +
                          (" gains 3 Standing and 1 market strength." if i == 0
                           else " loses 3 Standing and gains 3 market strength."))
            options.append(block("option", "name = " + loc, "ai_chance = { base = " + ("100" if i == 0 else "0") + " }",
                                 "custom_effect_tooltip = " + tip, block("hidden_effect", action)))
        s.events.append("# " + f["note"] + "\n# " + f["source"] + "\n" +
                        block("country_event", "id = " + event, "title = " + event + ".t", "desc = " + event + ".d",
                              "picture = " + picture(event, "laboratory"), "is_triggered_only = yes",
                              "trigger = { " + ENABLED + " " + check(value, "=", -1) + " }", *options))
        s.selector(value + "_result", [(check(value, "=", 1), event + ".a"), (check(value, "=", 2), event + ".b"),
                                        (check(value, "=", -1), "USA_sv_fork_waiting")], "USA_sv_fork_future")
    s.label("USA_sv_fork_waiting", "Awaiting Washington's answer")
    s.label("USA_sv_fork_future", "No decision yet")
    s.effect("USA_sv_people_init", when(ENABLED + " " + no(flag("USA_sv_people_ready")),
                                        "set_country_flag = USA_sv_people_ready", *seed, call("USA_sv_refresh_people")))
    s.effect("USA_sv_firm_decisions", when(ENABLED + " date < 2005.1.1", *pulse))


def generate():
    s = Script("people")
    people, forks = load("people"), load("forks")
    unique(people, "id", 20)
    unique(forks, "key", 6)
    unique(forks, "id", 6)
    careers(s, people)
    decisions(s, forks)
    return s.files()
