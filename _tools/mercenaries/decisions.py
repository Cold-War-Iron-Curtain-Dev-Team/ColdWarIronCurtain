"""The decision layer: four decision categories, their decisions and the events they open.

Play happens here. Every decision and every event option calls one effect of
common/scripted_effects/CWIC_Mercenaries_orders.txt (hand-kept), so the tests can run it.
The windows written by register.py only show.
"""
from catalogue import *
from common import *
import texts

EVENTS = ["add_namespace = cwic_merc"]
COUNT = [0]       # decisions written, for the build's last line

# Icon of the order decision for each kind of work, in the order of JOBS.
JOB_ICONS = ["hol_draw_up_staff_plans", "generic_construction", "generic_trucks", "generic_merge_plant_materiel",
             "generic_air", "infiltrate_state", "generic_army_support", "generic_police_action", "generic_civil_support",
             "generic_military", "generic_tank", "generic_operation"]
FIELD = (10, 11)
# Icons of the works (the order of FACILITIES), the stores (KIT) and the arms of the squads.
BUILD_ICONS = ["generic_military", "generic_construction", "generic_army_support", "generic_factory", "infiltrate_state",
               "generic_civil_support", "generic_merge_plant_materiel", "generic_tank", "generic_air", "oppression",
               "generic_construction", "generic_research"]
KIT_ICONS = ["generic_merge_plant_materiel", "generic_merge_plant_materiel", "generic_trucks", "generic_trucks",
             "generic_merge_plant_tank", "generic_merge_plant_tank", "generic_tank", "generic_merge_plant_aircraft",
             "generic_air", "generic_merge_plant_aircraft", "generic_electricity"]
ARM_ICONS = ["generic_military", "generic_tank", "hol_draw_up_staff_plans"]


def tip(key, text=None):
    """The tooltip's words are in texts.TIPS."""
    return "custom_effect_tooltip = " + loc(key, texts.TIPS[key] if text is None else text)


def run(*lines):
    return block("hidden_effect", *lines)


def need(key, test, text=None):
    """A condition with a line of its own in the decision's tooltip. The words are in texts.TIPS."""
    return ("custom_trigger_tooltip = { tooltip = " + loc(key, texts.TIPS[key] if text is None else text) + " " +
            test + " }")


def funds(n):
    """The company's own account holds n million."""
    return need(f"CM_funds{n}_tt", "NOT = { " + check(f"cm_funds < {n}") + " }", texts.TIPS["CM_funds_tt"].format(n=n))


def based():
    return need("CM_based_tt", "cwic_merc_based = yes")


def known(var):
    """The staff has named a file (cwic_merc_d_staff_work): the variable is set and is not -1."""
    return f"has_variable = {var} " + check(f"{var} > -1")


def cost(millions):
    """The mod's own way of showing a money price on a decision (FRE_ECO_has_50_mil and others)."""
    key = f"CM_cost_{millions}"
    loc(key, f"£dollarsmall  §G{millions}M§!")
    loc(key + "_blocked", f"£dollarsmall  §R{millions}M§!")
    return join(block("custom_cost_trigger", tmp("cmt_bill", millions), call("d_can_pay")), "custom_cost_text = " + key)


def decision(key, title, desc, *body):
    loc(key, title)
    loc(key + "_desc", desc)
    COUNT[0] += 1
    return block(key, *body, "ai_will_do = { factor = 0 }")


def event(n, title, desc, picture, *options, extra=""):
    key = f"cwic_merc.{n}"
    opts = []
    for j, (text, *body) in enumerate(options):
        # Not .a, .b, .c: the fourth letter would be the key of the description.
        opts.append(block("option", "name = " + loc(f"{key}.o{j + 1}", texts.option(n, j + 1, text)), *body))
    EVENTS.append(join(texts.sources(n), block("country_event", "id = " + key, *texts.head(n, key, title, desc),
                       "picture = " + picture, "is_triggered_only = yes", texts.day_line(n), extra, *opts)))


def pick(n, effect_name):
    return run(put("cm_pick", n), call(effect_name))


def categories():
    for key, (title, desc) in texts.CATEGORIES.items():
        loc(key, title)
        loc(key + "_desc", desc)
    write("common/decisions/categories/CWIC_Mercenaries.txt", join(
        "# Written by _tools/mercenaries/decisions.py. The headers are in interface/CWIC_Mercenaries_register.gui.",
        block("CM_affairs", "icon = infiltration", "priority = 59", "allowed = { always = yes }",
              "visible = { cwic_merc_enabled = yes is_ai = no NOT = { tag = UNS } }",
              "scripted_gui = cm_affairs_header_gui"),
        block("CM_company", "icon = generic_arms_trade", "priority = 58", "allowed = { always = yes }",
              "visible = { cwic_merc_has_company = yes is_ai = no }",
              "scripted_gui = cm_company_header_gui"),
        block("CM_compound", "icon = construction", "priority = 57", "allowed = { always = yes }",
              "visible = { cwic_merc_has_company = yes is_ai = no }",
              "scripted_gui = cm_compound_header_gui"),
        block("CM_stores", "icon = generic_industry", "priority = 56", "allowed = { always = yes }",
              "visible = { cwic_merc_has_company = yes is_ai = no }",
              "scripted_gui = cm_stores_header_gui")))


def employer():
    out = []
    idle = "cwic_merc_eligible = yes " + check("cm_phase = 0")
    loc("CM_order_tt", texts.TIPS["CM_order_tt"])
    for i, (title, days, fee, threat, *_rest) in seq(JOBS):
        shown = fee + 6 if i in FIELD else fee
        seen = idle
        ready = ""
        if i in FIELD:
            seen += " has_war = yes"
            ready = "available = { " + call("d_field_possible") + " }"
        if i == 8:
            seen += " " + call("d_unrest")
        if i == 12:
            seen += " cwic_esp_has_service = yes"
        length = f"{days} days" if i not in FIELD else f"{days} days, renewable"
        price = f"from ${shown}M" if i in FIELD else f"${shown}M"
        out.append(decision(f"CM_order_{i}", "Contract: " + title,
                            f"{texts.JOB_NOTES[i - 1]}\\n\\nTerm: {length}. Fee: {price}. Risk: {threat} in 100.",
                            "icon = " + JOB_ICONS[i - 1], "fire_only_once = no", "visible = { " + seen + " }", ready,
                            cost(shown),
                            block("complete_effect", "custom_effect_tooltip = CM_order_tt", pick(i, "d_order"))))
    out.append(decision(
        "CM_invite", *texts.DECISIONS["CM_invite"],
        "icon = generic_political_discourse", "fire_only_once = no",
        "target_root_trigger = { is_ai = no " + check("cm_phase = 1") + " NOT = { has_variable = cm_invite } }",
        "target_array = global.cm_sponsors",
        "target_trigger = { FROM = { cwic_merc_has_company = yes NOT = { tag = ROOT } NOT = { has_war_with = ROOT } } }",
        "available = { FROM = { cwic_merc_based = yes } }",
        block("complete_effect", tip("CM_invite_tt"),
              run(call("d_invite")))))
    out.append(decision(
        "CM_withdraw", *texts.DECISIONS["CM_withdraw"],
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 1") + " }",
        block("complete_effect", tip("CM_withdraw_tt"),
              run(call("d_cancel")))))
    out.append(decision(
        "CM_terminate", *texts.DECISIONS["CM_terminate"],
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " }",
        block("complete_effect", tip("CM_terminate_tt"),
              run(call("d_cancel")))))
    loc("CM_renew_days_tt", texts.TIPS["CM_renew_days_tt"])
    out.append(decision(
        "CM_renew", *texts.DECISIONS["CM_renew"],
        "icon = generic_military", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " cwic_merc_is_field = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_renew_days_tt " + check("cm_days < 31") + " } "
        "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes }",
        block("complete_effect", tip("CM_renew_tt"),
              run(call("d_renew")))))
    out.append(decision(
        "CM_quiet_on", *texts.DECISIONS["CM_quiet_on"],
        "icon = generic_operation", "fire_only_once = no",
        "visible = { cwic_merc_eligible = yes NOT = { has_country_flag = cm_quiet } }",
        block("complete_effect", tip("CM_quiet_on_tt"),
              "set_country_flag = cm_quiet")))
    out.append(decision(
        "CM_quiet_off", *texts.DECISIONS["CM_quiet_off"],
        "icon = generic_political_discourse", "fire_only_once = no",
        "visible = { has_country_flag = cm_quiet }",
        block("complete_effect", tip("CM_quiet_off_tt"),
              "clr_country_flag = cm_quiet")))
    loc("CM_charter_pp_tt", texts.TIPS["CM_charter_pp_tt"])
    out.append(decision(
        "CM_charter", *texts.DECISIONS["CM_charter"],
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { cwic_merc_full = yes cwic_merc_eligible = yes NOT = { has_country_flag = cm_company } "
        "NOT = { has_country_flag = cm_dormant } }",
        "available = { custom_trigger_tooltip = { tooltip = CM_charter_pp_tt cwic_merc_d_can_charter = yes } }",
        cost(25),
        block("complete_effect", tip("CM_charter_tt"), run(call("d_charter")))))
    out.append(decision(
        "CM_revive", *texts.DECISIONS["CM_revive"],
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { has_country_flag = cm_dormant cwic_merc_enabled = yes }",
        "available = { cwic_merc_eligible = yes }",
        block("complete_effect", tip("CM_revive_tt"), run(call("d_revive")))))
    return out


def company():
    out = []
    out.append(decision(
        "CM_answer", *texts.DECISIONS["CM_answer"],
        "icon = generic_army_support", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes }",
        "target_array = global.cm_board",
        "target_trigger = { FROM = { " + check("cm_phase = 1") + " NOT = { has_war_with = ROOT } "
        "OR = { NOT = { has_variable = cm_invite } " + check("cm_invite = ROOT.id") + " } } }",
        "available = { cwic_merc_based = yes custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_slot_tt", texts.TIPS["CM_answer_slot_tt"]) + " " +
        check("cm_clients^num < cm_slots") + " } custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_loyal_tt", texts.TIPS["CM_answer_loyal_tt"]) + " " + check("cm_loyalty > 19") + " } }",
        block("complete_effect", tip("CM_answer_tt"), run(call("d_answer")))))
    out.append(decision(
        "CM_recall", *texts.DECISIONS["CM_recall"],
        "icon = generic_break_treaty", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes " + check("cm_clients^num > 0") + " }",
        "target_array = cm_clients",
        "target_trigger = { FROM = { " + check("cm_phase = 2") + " has_variable = cm_provider " +
        check("cm_provider = ROOT.id") + " } }",
        block("complete_effect", tip("CM_recall_tt"), run(call("d_recall")))))
    out.append(decision(
        "CM_subsidy", *texts.DECISIONS["CM_subsidy"],
        "icon = generic_fundraising", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }", cost(10),
        block("complete_effect", tip("CM_subsidy_tt"), run(call("d_subsidy")))))
    out.append(decision(
        "CM_dividend", *texts.DECISIONS["CM_dividend"],
        "icon = generic_industry", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { " + funds(10) + " }",
        block("complete_effect", tip("CM_dividend_tt"),
              run(call("d_dividend")))))
    out.append(decision(
        "CM_settlement", *texts.DECISIONS["CM_settlement"],
        "icon = eng_trade_unions_support", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { " + funds(3) + " }",
        block("complete_effect", tip("CM_settlement_tt"),
              run(call("d_settlement")))))
    loc("CM_exposure10_tt", texts.TIPS["CM_exposure10_tt"])
    out.append(decision(
        "CM_security", *texts.DECISIONS["CM_security"],
        "icon = oppression", "fire_only_once = no", "days_re_enable = 30", "cost = 15",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_exposure10_tt " + check("cm_exposure > 9") + " } }",
        block("complete_effect", tip("CM_security_tt"), run(call("d_security")))))
    out.append(decision(
        "CM_open_register", *texts.DECISIONS["CM_open_register"],
        "icon = generic_research", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + check("cm_reg_open = 0") + " }",
        block("complete_effect", run(call("d_open_register")))))
    return out


def staff():
    """The company's own people and its direction (the CM_company category)."""
    out = []
    out.append(decision(
        "CM_board", *texts.DECISIONS["CM_board"],
        "icon = generic_civil_support", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
        "available = { " + based() + " " + need("CM_board_room_tt", check("cm_staff < cm_staff_cap")) + " " +
        need("CM_board_left_tt", "OR = { NOT = { has_country_flag = cm_board_sat } " + check("cm_c_left > 0") + " }") + " }",
        block("complete_effect", tip("CM_board_tt"), run(call("d_board")))))
    out.append(decision(
        "CM_promotions", *texts.DECISIONS["CM_promotions"],
        "icon = hol_draw_up_staff_plans", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + known("cm_pr1") + " }",
        "available = { " + based() + " " + funds(2) + " }",
        block("complete_effect", tip("CM_promotions_tt"), run(call("d_ask_promotions")))))
    out.append(decision(
        "CM_ransom", *texts.DECISIONS["CM_ransom"],
        "icon = generic_arrest", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + known("cm_lost_p") + " }",
        "available = { " + based() + " " + funds(4) + " }",
        block("complete_effect", tip("CM_ransom_tt"), run(call("d_ransom")))))
    out.append(decision(
        "CM_discharge", *texts.DECISIONS["CM_discharge"],
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + known("cm_weak_p") + " NOT = { " + check("cm_staff < cm_staff_cap") + " } }",
        "available = { " + based() + " " + need("CM_staff2_tt", check("cm_staff > 2")) + " }",
        block("complete_effect", tip("CM_discharge_tt"), run(call("d_discharge")))))
    # The four standing orders on postings: only the next in turn is shown, so the list keeps one line.
    for i, (title, meaning) in seq(texts.POSTINGS):
        before = 4 if i == 1 else i - 1
        out.append(decision(
            f"CM_postings_{i}", title, texts.POSTING_NOTE + meaning,
            "icon = generic_political_discourse", "fire_only_once = no",
            "visible = { cwic_merc_has_company = yes " + check(f"cm_policy = {before}") + " }",
            block("complete_effect", tip("CM_postings_tt"), pick(i, "d_postings"))))
    out.append(decision(
        "CM_reform", *texts.DECISIONS["CM_reform"],
        "icon = generic_speech", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes NOT = { has_country_flag = cm_kahle } }",
        "available = { " + based() + " " + need("CM_reform_year_tt", "NOT = { has_country_flag = cm_reform }") + " " +
        funds(8) + " }",
        block("complete_effect", tip("CM_reform_tt"), run(call("d_ask_reform")))))
    out.append(decision(
        "CM_director", *texts.DECISIONS["CM_director"],
        "icon = generic_political_rally", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
        "available = { " + based() + " " + funds(3) + " }",
        block("complete_effect", tip("CM_director_tt"), run(call("d_ask_director")))))
    out.append(decision(
        "CM_move", *texts.DECISIONS["CM_move"],
        "icon = generic_trucks", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
        "available = { " + need("CM_not_moving_tt", "NOT = { has_country_flag = cm_moving }") + " " + funds(5) + " }",
        block("complete_effect", tip("CM_move_tt"), run(call("d_ask_move")))))
    return out


def compound():
    """Works and squads (the CM_compound category)."""
    out = []
    for i, ((name, _old), (note, gain)) in seq(zip(FACILITIES, texts.BUILD_NOTES)):
        gate = ""
        if i == 9:
            gate = "has_tech = early_helicopter"
        if i == 12:
            gate = need("CM_class5_tt", check("cm_level = 5"))
        out.append(decision(
            f"CM_build_{i}", "Works: " + name, note + "\\n\\n" + gain + texts.BUILD_TERMS.format(i=i),
            "icon = " + BUILD_ICONS[i - 1], "fire_only_once = no",
            "visible = { cwic_merc_has_company = yes " + check(f"cm_building^{i} < 5") + " }",
            "available = { " + based() + " " +
            need("CM_build_once_tt", "NOT = { " + check(f"cm_queue^0 = {i}") + " } NOT = { " + check(f"cm_queue^1 = {i}") + " }") +
            " " + need("CM_crew_tt", "cwic_merc_d_crew_free = yes") + " " +
            need(f"CM_build_funds_tt_{i}", tmp("cmt_c", f"cm_bcost^{i}") + " NOT = { " + check("cm_funds < cmt_c") + " }",
                 texts.TIPS["CM_build_funds_tt"].format(i=i)) + " " + gate + " }",
            block("complete_effect", tip(f"CM_build_tt_{i}", texts.TIPS["CM_build_tt"].format(i=i)), pick(i, "d_build"))))
    for arm, (title, line) in seq(texts.SQUAD_DECISIONS):
        out.append(decision(
            f"CM_squad_{arm}", title, texts.SQUAD_NOTE + line,
            "icon = " + ARM_ICONS[arm - 1], "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
            "available = { " + based() + " }",
            block("complete_effect", tip("CM_squad_plan_tt"), pick(arm, "d_squad_plan"))))
    out.append(decision(
        "CM_drill", *texts.DECISIONS["CM_drill"],
        "icon = generic_army_support", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + known("cm_drill_s") + " }",
        "available = { " + based() + " " + funds(2) + " }",
        block("complete_effect", tip("CM_drill_tt"), run(call("d_drill")))))
    return out


def stores():
    """Lots, repairs and the engineers' programmes (the CM_stores category)."""
    out = []
    for i, ((name, price), note) in seq(zip(KIT, texts.KIT_NOTES)):
        gate = ""
        if 5 <= i <= 7:
            gate = need("CM_motor_tt", check("cm_building^8 > 0"))
        if 8 <= i <= 10:
            gate = need("CM_air_tt", check("cm_building^9 > 0"))
        out.append(decision(
            f"CM_buy_{i}", "Stores: " + name, note + texts.KIT_TERMS.format(i=i, price=price),
            "icon = " + KIT_ICONS[i - 1], "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
            "available = { " + based() + " " + funds(price) + " " + gate + " }",
            block("complete_effect", tip(f"CM_buy_tt_{price}", texts.TIPS["CM_buy_tt"].format(price=price)),
                  pick(i, "d_buy"))))
    out.append(decision(
        "CM_repair", *texts.DECISIONS["CM_repair"],
        "icon = generic_factory", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + check("cm_fix_kit > 0") + " }",
        "available = { " + based() + " " + need("CM_repair_funds_tt", "NOT = { " + check("cm_funds < cm_fix_cost") + " }") + " }",
        block("complete_effect", tip("CM_repair_tt"), run(call("d_repair")))))
    out.append(decision(
        "CM_rifles", *texts.DECISIONS["CM_rifles"],
        "icon = generic_merge_plant_materiel", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }",
        "available = { " + based() + " " + need("CM_rifles_stock_tt", "has_equipment = { infantry_equipment_1 > 99 }") + " }",
        block("complete_effect", tip("CM_rifles_tt"), run(call("d_rifles")))))
    for i, ((name, tech, _field, _job, _old), (note, gain)) in seq(zip(PROGRAMS, texts.PROGRAM_NOTES)):
        proto = i > 5
        fee = 35 if proto else 6
        seen = "cwic_merc_has_company = yes " + check(f"cm_tech^{i} = 0") + " NOT = { " + check(f"cm_project = {i}") + " }"
        gate = ""
        if proto:
            seen += " " + check("cm_level = 5")
            gate = (need("CM_lab_tt", check("cm_building^12 > 0")) + " " +
                    need("CM_engineers10_tt", check("cm_skill^2 > 9")))
        out.append(decision(
            f"CM_fund_{i}", ("Prototype: " if proto else "Programme: ") + name,
            note + "\\n\\n" + gain + texts.PROGRAM_TERMS[proto],
            "icon = generic_research", "fire_only_once = no", "visible = { " + seen + " }",
            "available = { " + based() + " " + need("CM_fund_idle_tt", check("cm_project = 0")) + " " +
            need("CM_fund_staff_tt", check("cm_skill^2 > 0")) + " has_tech = " + tech + " " + gate + " " + funds(fee) + " }",
            block("complete_effect", tip(f"CM_fund_tt_{fee}", texts.TIPS["CM_fund_tt"].format(fee=fee)), pick(i, "d_fund"))))
    for k, icon in seq(["generic_research", "generic_industry", "generic_fundraising"]):
        out.append(decision(
            f"CM_design_{k}", *texts.DECISIONS[f"CM_design_{k}"],
            "icon = " + icon, "fire_only_once = no",
            "visible = { cwic_merc_has_company = yes " + check("cm_result = 1") + " }",
            "available = { " + based() + " }",
            block("complete_effect", tip(f"CM_design_{k}_tt"), pick(k, "d_design"))))
    return out


def decisions():
    out = employer()
    loc("CM_kahle", texts.DECISIONS["CM_kahle"][0])
    loc("CM_kahle_desc", texts.DECISIONS["CM_kahle"][1])
    COUNT[0] += 1
    kahle = block(
        "CM_kahle", "icon = mercenary cost = 0 fire_only_once = yes",
        "visible = { has_country_flag = cm_kahle_permitted cwic_merc_enabled = yes NOT = { has_country_flag = cm_company } }",
        "available = { cwic_merc_eligible = yes has_political_power > 24 OR = { AND = { cwic_economy_enabled = yes "
        "NOT = { check_variable = { currentMoney < 0.025 } } } AND = { cwic_economy_disabled = yes has_political_power > 49 } } }",
        "complete_effect = { cwic_merc_setup = yes set_variable = { cm_site = capital } set_country_flag = cm_kahle "
        "set_variable = { cm_name = 7 } set_variable = { cm_charter = 3 } cwic_merc_establish_company = yes }",
        "ai_will_do = { factor = 0 }")
    write("common/decisions/CWIC_Mercenaries.txt", join(
        "# Written by _tools/mercenaries/decisions.py. Effects: common/scripted_effects/CWIC_Mercenaries_orders.txt.",
        block("CM_affairs", *out, kahle), block("CM_company", *company(), *staff()),
        block("CM_compound", *compound()), block("CM_stores", *stores())))


def events():
    selector("order_grade", [("cwic_merc_is_field = yes", " Grade of formation: [CM_package].")], "")
    afford = "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes"
    firms = []
    for k in (1, 2, 3):
        name = choices(f"short{k}", f"cm_short{k}", FIRMS, f"[?global.cm_founder^cm_short{k}.GetAdjective] Veterans")
        # The event frame holds five options (seen in the game run of 2026-12-21): the third firm is offered
        # only when the country's own company is not.
        third = " NOT = { cwic_merc_d_own_ready = yes }" if k == 3 else ""
        firms.append(("",
                      "trigger = { " + check(f"cm_short{k} > 0") + " " + afford + third + " }",
                      tip(f"CM_engage_tt_{k}", texts.TIPS["CM_engage_tt"]), pick(k, "d_engage")))
    event(20, "", "",
          "GFX_report_event_generic_read_write",
          ("", "trigger = { " + afford + " }",
           tip("CM_tender_tt"),
           run(call("d_tender"))),
          *firms,
          ("", "trigger = { cwic_merc_has_company = yes cwic_merc_d_own_ready = yes " + afford + " }",
           tip("CM_own_tt"),
           run(call("d_own"))),
          ("", run(call("d_drop"))))
    event(21, "", "",
          "GFX_report_event_military_planning",
          *[("", "trigger = { " + tmp("cmt_bill", f"cm_fg{g}") + " " + call("d_can_pay") + " }",
             pick(g, "d_grade")) for g in (1, 2, 3, 4)],
          ("", run(call("d_drop"))))
    loc("CM_found_cost_tt", texts.TIPS["CM_found_cost_tt"])
    event(22, "", "",
          "GFX_report_event_generic_sign_treaty1",
          *[("", "trigger = { cwic_merc_can_found = yes }", "custom_effect_tooltip = CM_found_cost_tt",
             tip(f"CM_found_tt_{i}", form), pick(i, "d_found")) for i, form in seq(texts.FORMS)],
          # Five forms fill the frame. This one is there only so the event can never be without an option.
          ("", "trigger = { NOT = { cwic_merc_can_found = yes } }"))
    for k in (1, 3):
        choices(f"pk{k}_call", f"cm_pk{k}_s", CALLSIGNS, start=0)
        choices(f"pk{k}_role", f"cm_srole^cm_pk{k}_s", SQUADS)
    ok3 = check("cm_pk3_ok = 1")
    selector("pk3_line", [(call("fam_" + family) + " " + ok3, texts.PK3[family]) for family in ("us", "uk")] +
             [(ok3, texts.PK3["gen"])], "")
    selector("pk_note", [("OR = { " + check("cm_pk1_ok = 1") + " " + check("cm_pk2_ok = 1") + " " + ok3 + " }", "")],
             texts.PK_NOTE)
    event(23, "", "",
          "GFX_report_event_military_planning",
          ("", "trigger = { " + check("cm_pk1_ok = 1") + " }", pick(1, "d_send")),
          ("", "trigger = { " + check("cm_pk2_ok = 1") + " }", pick(2, "d_send")),
          ("", "trigger = { " + ok3 + " }", pick(3, "d_send")),
          ("", run(call("d_decline"))))
    event(24, "", "",
          "GFX_report_event_generic_read_write",
          ("", tip("CM_named_tt")))
    event(25, "", "",
          "GFX_report_event_generic_read_write", ("",))
    own_business()
    write("events/CWIC_Mercenaries_orders.txt", join(
        "# Written by _tools/mercenaries/decisions.py: the events the decisions open (ids 20 and up).", *EVENTS))


def own_business():
    """The papers of the company's own business (30 to 35). The staff proposes; an option chooses."""
    based = "cwic_merc_based = yes"

    def holds(n):
        return "NOT = { " + check(f"cm_funds < {n}") + " }"
    loc("CM_hire_exam_tt", texts.TIPS["CM_hire_exam_tt"])
    event(30, "", "", "GFX_report_event_generic_read_write",
          *[("", "trigger = { " + based + " " + check(f"cm_c_open^{k - 1} = 1") + " " + check("cm_staff < cm_staff_cap") +
             " NOT = { " + check("cm_funds < cm_tuition") + " } }", tip("CM_hire_tt"),
             cond("OR = { " + " ".join(check(f"cm_c_src^{k - 1} = {src}") for src in (3, 4, 6)) + " }",
                  "custom_effect_tooltip = CM_hire_exam_tt"),
             pick(k, "d_hire")) for k in (1, 2, 3)],
          ("",))
    event(31, "", "", "GFX_report_event_military_planning",
          *[("", "trigger = { " + based + " " + check(f"cm_pr{k} > -1") + " " + holds(2) + " }", tip("CM_promote_tt"),
             pick(k, "d_promote")) for k in (1, 2, 3, 4)],
          ("",))
    event(32, "", "", "GFX_report_event_generic_read_write",
          *[("", "trigger = { " + check(f"cm_sv^num > {k - 1}") + " " + holds(5) + " NOT = { has_country_flag = cm_moving } }",
             tip("CM_move_cost_tt"), pick(k, "d_move")) for k in (1, 2, 3, 4)],
          ("",))
    event(33, "", "", "GFX_report_event_generic_sign_treaty1",
          *[("", "trigger = { " + based + " NOT = { " + check(f"cm_charter = {i}") + " } " + holds(8) +
             " NOT = { has_country_flag = cm_reform } NOT = { has_country_flag = cm_kahle } }",
             tip("CM_reform_cost_tt"), tip(f"CM_found_tt_{i}", form), pick(i, "d_reform")) for i, form in seq(texts.FORMS)],
          ("",))
    event(34, "", "", "GFX_report_event_generic_read_write",
          *[("", "trigger = { " + based + " " + holds(3) + " }", tip("CM_appoint_tt"), pick(k, "d_appoint"))
            for k in (1, 2, 3)],
          ("",))
    trades = {trade: arm for arm, listed in texts.ARMS_OF_SQUADS.items() for trade in listed}
    event(35, "", "", "GFX_report_event_military_planning",
          *[("", "trigger = { " + check(f"cm_arm = {trades[t]}") + " " + tmp("cmt_trade", t) + " " +
             call("d_trade_offered") + " }", tip("CM_squad_tt"), pick(t, "d_squad")) for t in range(1, 11)],
          ("",))


def build():
    categories()
    decisions()
    events()
