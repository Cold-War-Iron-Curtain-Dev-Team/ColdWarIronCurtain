"""Generate the finite selections and the locked contract templates together."""
from catalogue import *
from common import *


# What is kept of each of the three candidates before the recruiting board, one array each.
CANDIDATE = ["cm_c_origin", "cm_c_first", "cm_c_last", "cm_c_age", "cm_c_trust", "cm_c_face", "cm_c_src", "cm_c_dept",
             "cm_c_open", "cm_c_top"] + [f"cm_c_g{i}" for i in range(1, 7)]


def tables():
    rules = []
    rules.append(effect("quote", switch("cm_job", {
        i: join(put("cm_term", days), put("cm_quote", fee), put("cm_threat", risk),
                put("cm_match", team), put("cm_recommended", kit))
        for i, (_, days, fee, risk, team, kit, _) in seq(JOBS)}),
        cond("cwic_merc_is_field = yes", add("cm_quote", "{ value = cm_grade multiply = 6 }")),
        cond("has_country_flag = cm_contacts", add("cm_quote", -1)),
        cond(check("cm_discretion = 2")+" NOT = { check_variable = { cm_job = 12 } }",add("cm_quote",3))))
    rules.append(effect("capacity", switch("cm_level", {
        i: join(put("cm_squad_cap", cap), put("cm_staff_cap", cap * 6),
                put("cm_need_rep", 18*i), put("cm_need_wins", (2,5,10,18,0)[i-1]), put("cm_need_skill", 3*i))
        for i, cap in seq([2,4,8,12,16])})))
    rules.append(effect("costs",
        switch("cm_kit", {i: put("cm_price", fee) for i, (_, fee) in seq(KIT)}),
        put("cm_construction", "{ value = cm_building^cm_fac add = 1 multiply = 3 }"),
        put("cm_tuition", 2),
        cond("OR = { check_variable = { cm_charter = 4 } check_variable = { cm_charter = 3 } has_global_flag = cm_demobilization }",
             put("cm_tuition", 1)),
        put("cm_repair", "{ value = cm_price multiply = 0.50 subtract = cm_industry }"),
        cond(check("cm_building^8 > 1"), add("cm_repair", -1)),
        "round_variable = cm_repair", "clamp_variable = { var = cm_repair min = 1 max = 20 }",
        switch("cm_program", {i: join(put("cm_research_fee", 6 if i<=5 else 35),
                                       put("cm_proposed_test", job)) for i, (_, _, _, job, _) in seq(PROGRAMS)})))
    rules.append(effect("measure", switch("cm_assignment", {i: tmp("cm_points", f"cm_grade{i}^cm_i") for i in range(1,7)})))
    rules.append(effect("roll_grades", *(join(
        "set_variable_to_random = { var = cm_roll min = 1 max = 5 integer = yes }",
        cond(check(f"cm_expert = {i}"), "set_variable_to_random = { var = cm_roll min = 4 max = 6 integer = yes }",
             "random = { chance = 4 set_variable = { cm_roll = 6 } }"),
        push(f"cm_grade{i}", "cm_roll")) for i in range(1,7))))
    rules.append(effect("promote", switch("cm_task^cm_p", {
        i:join(add(f"cm_grade{i}^cm_p", 1), f"clamp_variable = {{ var = cm_grade{i}^cm_p min = 1 max = 6 }}")
        for i in range(1,7)}), add("cm_rank^cm_p", 1)))
    rules.append(effect("license", switch("cm_project", {
        i: join("add_tech_bonus = { name = "+loc("CM_bonus_"+str(i), name)+" bonus = 0.25 uses = 1 category = "+cat+" }",
                put("cm_tech^cm_project", 2), put("cm_project", 0), put("cm_result", 0))
        for i,(name,_,cat,_,_) in seq(PROGRAMS) if cat})))
    # A candidate before the recruiting board (cwic_merc_d_roll_candidate): the same draws as
    # roll_grades makes, kept beside his name until he is engaged. cmt_k is his place, cmt_dept his trade.
    rules.append(effect("clear_candidates", *(join("clear_array = " + name, *[push(name, 0)] * 3) for name in CANDIDATE)))
    rules.append(effect("roll_candidate_grades", *(join(
        "set_variable_to_random = { var = cm_roll min = 1 max = 5 integer = yes }",
        cond(check(f"cmt_dept = {i}"), "set_variable_to_random = { var = cm_roll min = 4 max = 6 integer = yes }",
             "random = { chance = 4 set_variable = { cm_roll = 6 } }", put("cm_c_top^cmt_k", "cm_roll")),
        put(f"cm_c_g{i}^cmt_k", "cm_roll")) for i in range(1, 7))))
    rules.append(effect("enlist_candidate_grades", *(join(
        tmp("cmt_v", f"cm_c_g{i}^cmt_k"), push(f"cm_grade{i}", "cmt_v")) for i in range(1, 7))))
    # The name list of the sponsor's own country (0: none, and staff come from every list).
    rules.append(effect("home_pool", put("cm_home", 0),
                        *(cond("tag = " + tag, put("cm_home", pool)) for tag, pool in HOME.items())))
    write("common/scripted_effects/CWIC_Mercenaries_tables.txt", join(*rules))
    marks = ["# Whose form a paper takes, and of what age (catalogue.py: FAMILIES, PERIODS)."]
    for family, tags in FAMILIES.items():
        marks.append(effect("fam_" + family, block("OR", *("original_tag = " + tag for tag in tags)) if tags else "always = no"))
    marks.append(effect("fam_gen", *("NOT = { " + call("fam_" + family) + " }" for family in FAMILIES)))
    marks.extend(effect("era_" + period, test) for period, test in PERIODS.items())
    write("common/scripted_triggers/CWIC_Mercenaries_tables.txt", join(effect("has_design",
        block("OR", *(block("AND", check(f"cm_program = {i}"), "has_tech = "+tech)
                      for i,(_,tech,*_) in seq(PROGRAMS)))), *marks))


def units():
    # No changes to legacy pmc or mercenaries. One private battalion type per grade.
    grade_descs = [
        "Lightly equipped irregulars and hasty local levies organized under foreign cadre supervision for low-intensity holding duties.",
        "Veteran light infantry recruited from demobilized armies, outfitted for austere bush warfare, patrols, and perimeter security.",
        "Truck-mounted infantry columns equipped for rapid flank response, highway escort, and mobile counterinsurgency operations.",
        "Career soldiers of fortune and former special-operations personnel deployed under a full-spectrum combat contract.",
    ]
    sub, spawn, cleanup, counts = [], {}, [], []
    for i,grade in seq(GRADES):
        key = f"cm_detachment_{i}"
        name = f"CWIC - Contract {grade}"
        loc(key, grade+" Contract Battalion")
        loc(key+"_desc", grade_descs[i - 1])
        sub.append(block(key,
            "sprite = infantry", "map_icon_category = infantry", "group = infantry",
            "active = no", "priority = 500", "ai_priority = 0", "type = { infantry }",
            "categories = { category_mercenary category_front_line category_all_infantry category_army }",
            "manpower = 500", "training_time = 120", "weight = 0.5", "combat_width = 2",
            f"max_organisation = {32+8*i}", "default_morale = 0.3", "max_strength = 18",
            "supply_consumption = 0.06", "suppression = 1",
            "maximum_speed = "+("0.5" if i==3 else "0.2"),
            "essential = { infantry_equipment }",
            "need = { infantry_equipment = 60"+(" motorized_equipment = 10" if i==3 else "")+" }",
            f"defense = {0.04*i:.2f}", f"soft_attack = {0.03*i:.2f}"))
        reg = [f"{key} = {{ x = {j//3} y = {j%3} }}" for j in range(i+2)]
        def unit(xp):
            return block("create_unit", 'owner = PREV', f"id = {881900+i}",
                'division = "name = \\"'+grade+' Expeditionary Group\\" division_template = \\"'+name+'\\" start_experience_factor = '+xp+'"')
        spawn[i] = join(block("division_template", f'name = "{name}"', "is_locked = yes", block("regiments", *reg)),
                        block("capital_scope", cond(check("PREV.cm_veteran > 49"),unit("0.70")),
                              block("else", unit("0.30"))), put("cm_expected", i+2))
        cleanup.append(cond(check(f"cm_grade = {i}")+f' has_template = "{name}"',
                    f'delete_unit = {{ id = {881900+i} division_template = "{name}" disband = no }}',
                    f'delete_unit_template_and_units = {{ division_template = "{name}" disband = no }}'))
        counts.append(cond(check(f"cm_grade = {i}"),put("cm_present",f"num_battalions_with_type@{key}")))
    write("common/units/CWIC_Mercenaries.txt", block("sub_units", *sub))
    # num_battalions_with_type@<type> reads each type as a token; the game asks for it to be listed here
    # ("can cause OOS" in error.log otherwise, seen in the game run of 2026-12-21).
    write("common/synchronized_dynamic_tokens/CWIC_Mercenaries.txt",
          join("# Contract battalion types counted by num_battalions_with_type. Written by _tools/mercenaries.",
               *[f"cm_detachment_{i}" for i,_ in seq(GRADES)]))
    write("common/scripted_effects/CWIC_Mercenaries_field.txt",
          join(effect("deploy",switch("cm_grade", spawn)),effect("withdraw",*cleanup),effect("count_field",*counts)))


# --- The firms for hire -----------------------------------------------------------------------

MONTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)  # the game has no 29 February


def day(date, step):
    """The game date one day before (step -1) or after (step 1) the one given."""
    y, m, d = map(int, date.split("."))
    d += step
    if d < 1:
        m -= 1
        if m < 1:
            y, m = y - 1, 12
        d = MONTHS[m - 1]
    elif d > MONTHS[m - 1]:
        d, m = 1, m + 1
        if m > 12:
            y, m = y + 1, 1
    return f"{y}.{m}.{d}"


def between(first, last):
    """The condition 'from this day to that day', either end open."""
    return " ".join(([f"date > {day(first, -1)}"] if first else []) + ([f"date < {day(last, 1)}"] if last else []))


def dated(name, rows, default="-"):
    """A scripted text that changes on given days: rows are (last day, text), the last row open."""
    assert rows[-1][0] is None, name
    return selector(name, [(f"date < {day(last, 1)}", text) for last, text in rows[:-1]], rows[-1][1])


def today():
    """The day of the month, for the date line of a paper. The game prints its date only with the
    hour, and gives the year and the month by name but not the day (seen in the game, 2026-12-22).
    global.num_days is 365 times the year plus the day of the year, counted from 0."""
    starts = [sum(MONTHS[:m]) for m in range(1, 12)]
    months = [cond(check(f"cm_day > {start - 1}"), op("subtract_from_temp_variable", "cm_day", start), alt=bool(i))
              for i, start in enumerate(reversed(starts))]
    return effect("today", tmp("cm_day", "global.num_days"), op("modulo_temp_variable", "cm_day", 365), *months,
                  op("add_to_temp_variable", "cm_day", 1), put("global.cm_dd", "cm_day"))


def firms():
    count = len(FIRM_TABLE) + 1  # the arrays are read by firm number, and number 0 is no firm
    start = block("if", "limit = { NOT = { has_global_flag = cm_registry_1 } }", "set_global_flag = cm_registry_1",
                  block("for_loop_effect", f"end = {count} value = cm_reg",
                        *(push("global." + array, 18 if array == "cm_strength" else 0)
                          for array in ("cm_open", "cm_override", "cm_busy", "cm_strength", "cm_founder", "cm_balance"))),
                  *(put(f"global.cm_strength^{i}", row["power"]) for i, row in seq(FIRM_TABLE) if row["power"] != 18))
    doors = []
    for i, row in seq(FIRM_TABLE):
        # A firm whose name a country's own company has taken is that company now.
        test = join(between(row["opens"], row["closes"]), row["extra"], f"NOT = {{ has_global_flag = cm_own_{i} }}")
        doors.append(join(block("if", "limit = { " + test.replace("\n", " ") + " }", put(f"global.cm_open^{i}", 1)),
                          block("else", put(f"global.cm_open^{i}", 0))))
        if not isinstance(row["name"], str):
            dated(f"firm_{i}", row["name"])
    forced = block("for_loop_effect", f"start = 1 end = {count} value = cm_override_id",
                   cond(check("global.cm_override^cm_override_id = 1"), put("global.cm_open^cm_override_id", 1)))
    names = []
    for tag, first, last, forms, firm_id in OWN_NAMES:
        test = join("original_tag = " + tag, between(first, last),
                    ("OR = { " + " ".join(check(f"cm_charter = {form}") for form in forms) + " }" if forms and len(forms) > 1
                     else check(f"cm_charter = {forms[0]}") if forms else ""),
                    f"NOT = {{ has_global_flag = cm_own_{firm_id} }}")
        names.append(cond(test.replace("\n", " "), put("cm_name", own_name(firm_id)), f"set_global_flag = cm_own_{firm_id}",
                          alt=bool(names)))
    write("common/scripted_effects/CWIC_Mercenaries_firms.txt", join(
        "# Written by _tools/mercenaries/tables.py from catalogue.FIRM_TABLE and OWN_NAMES.",
        "# Which firms are on the hire list today. Run before the list is read.",
        effect("registry", start, *doors, forced),
        "# The real name a new company takes, where its country and date have one. The firm of that name closes.",
        effect("own_name", *names),
        "# The day of the month into global.cm_dd. Run by every event that is a dated paper.",
        today()))
    serves, known = [], []
    for i, row in seq(FIRM_TABLE):
        rules = [("OR = { " + " ".join(check(f"cm_job = {job}") for job in row["takes"]) + " }") if len(row["takes"]) > 1
                 else check(f"cm_job = {row['takes'][0]}")]
        if row["only"]:
            rules.append("tag = " + row["only"])
        if row["home"]:
            rules.append(f"NOT = {{ has_war_with = {row['home']} }}")
        serves.append(block("if", "limit = { " + check(f"cm_firm = {i}") + " }", *rules))
        if row["known"]:
            jobs = [check(f"cm_job = {job}") for job in row["known"]]
            known.append("AND = { " + check(f"cm_firm = {i}") + " " +
                         (jobs[0] if len(jobs) == 1 else "OR = { " + " ".join(jobs) + " }") + " }")
    # The Katanga and Congo cases name their own formations.
    known += ["AND = { " + check("cm_firm = 4") + " " + check("cm_case = 2") + " }",
              "AND = { " + check("cm_firm = 5") + " " + check("cm_case = 3") + " }"]
    write("common/scripted_triggers/CWIC_Mercenaries_firms.txt", join(
        "# Written by _tools/mercenaries/tables.py from catalogue.FIRM_TABLE.",
        "# The work a firm accepts and whom it will serve. A company that broke away from a sponsor takes any work.",
        effect("firm_serves", *serves),
        "# The work a firm is known for: better odds.",
        effect("d_firm_fits", block("OR", *known))))
