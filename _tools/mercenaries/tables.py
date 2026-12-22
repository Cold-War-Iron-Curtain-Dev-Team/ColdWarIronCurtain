"""Generate the finite selections and the locked contract templates together."""
from catalogue import *
from common import *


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
    # The name list of the sponsor's own country (0: none, and staff come from every list).
    rules.append(effect("home_pool", put("cm_home", 0),
                        *(cond("tag = " + tag, put("cm_home", pool)) for tag, pool in HOME.items())))
    write("common/scripted_effects/CWIC_Mercenaries_tables.txt", join(*rules))
    write("common/scripted_triggers/CWIC_Mercenaries_tables.txt", effect("has_design",
        block("OR", *(block("AND", check(f"cm_program = {i}"), "has_tech = "+tech)
                      for i,(_,tech,*_) in seq(PROGRAMS)))))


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
