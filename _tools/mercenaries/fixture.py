"""Write the native proof fixture: a test mod that drives the mercenary lifecycle in the game.

    python -B _tools/mercenaries/fixture.py [--base] [target folder] [isolated profile]

Not part of the mod. The fixture runs in USA's daily on_action on the first three days of a
new game and writes one line per check to game.log, each starting CWIC_MERCFX. Values are
copied into mfx_* variables before they are logged, so no log string holds an index or an @.

Without --base the fixture is a small mod that depends on CWIC (the full proof; the game then
needs about 16 GB of free commit). Enable mod/CWIC_Merc_Base.mod and mod/CWIC_Merc_Fixture.mod,
and check system.log for "Active Mod Count: 2": a mod the game drops leaves no error. With --base it is a mod for the bare game: a copy of the
mercenary files plus stand-ins for the CWIC names they call (the economy, the division limit,
the espionage and Malaya checks). That proves the script logic in the engine with little
memory; it does not prove the joins to CWIC.
"""
from pathlib import Path
import shutil
import sys

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
BASE = "--base" in sys.argv
MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
ENGINE = Path("G:/cwic-hoi4-probe/engine")
TARGET = Path(ARGS[0] if ARGS else "G:/cwic-hoi4-probe/" + ("merc-probe" if BASE else "merc-fixture"))
PROFILE = Path(ARGS[1] if len(ARGS) > 1 else "G:/cwic-hoi4-probe/runs/profile")
COPY = Path("G:/cwic-hoi4-probe/cwic")  # the isolated copy of the mod (cwic_copy_setup.ps1 refreshes it)
COPY_NAME = "CWIC Mercenaries Run Copy"
TAG = "CWIC_MERCFX"

STUB_TRIGGERS = """# Stand-ins for CWIC names, for the bare-game probe only.
cwic_economy_enabled = { always = yes }
cwic_economy_disabled = { always = no }
cwic_can_afford_upkeep = { always = yes }
cwic_can_afford_elective = {
	check_variable = { cwic_elective_cost > 0 }
	check_variable = { currentMoney > cwic_elective_cost }
}
CWIC_has_exceeded_maximum_divisions = { always = no }
CWIC_indochina_wartime_cap_active = { always = no }
cwic_esp_has_service = { always = no }
cwic_esp_network_at_least = { always = no }
MAL_emergency_contest_active = { always = no }
insurgency_check = { always = no }
"""
STUB_EFFECTS = """# Stand-ins for CWIC names, for the bare-game probe only.
cwic_change_money = { add_to_variable = { currentMoney = money_change_temp } }
cwic_try_elective_spend = {
	set_temp_variable = { cwic_elective_paid = 0 }
	if = {
		limit = { cwic_can_afford_elective = yes }
		subtract_from_variable = { currentMoney = cwic_elective_cost }
		set_temp_variable = { cwic_elective_paid = 1 }
	}
	set_temp_variable = { cwic_elective_cost = 0 }
}
MLA_shift_emergency_momentum = { }
"""


def snap(label, **values):
    """Copy each expression into a variable of the current scope, then log them all."""
    out, parts = [], []
    for i, (name, expr) in enumerate(values.items()):
        out.append(f"set_variable = {{ mfx_{i} = {expr} }}")
        parts.append(f"{name}=[?mfx_{i}|3]")
    out.append(f'log = "{TAG}|{label}|[THIS.GetTag]|' + "|".join(parts) + '"')
    return "\n".join(out)


def flags(label, **tests):
    """Evaluate each trigger in the current scope and log 1 or 0."""
    out, parts = [], []
    for i, (name, test) in enumerate(tests.items()):
        out.append(f"set_variable = {{ mfx_{i} = 0 }}")
        out.append(f"if = {{ limit = {{ {test} }} set_variable = {{ mfx_{i} = 1 }} }}")
        parts.append(f"{name}=[?mfx_{i}|0]")
    out.append(f'log = "{TAG}|{label}|[THIS.GetTag]|' + "|".join(parts) + '"')
    return "\n".join(out)


def say(label, text=""):
    return f'log = "{TAG}|{label}|[THIS.GetTag]|{text}"'


def scope(who, *body):
    inner = "\n".join(body).replace("\n", "\n\t")
    return f"{who} = {{\n\t{inner}\n}}"


def put(**values):
    return "\n".join(f"set_variable = {{ {k} = {v} }}" for k, v in values.items())


def tmp(**values):
    return "\n".join(f"set_temp_variable = {{ {k} = {v} }}" for k, v in values.items())


def call(*names):
    return "\n".join(f"cwic_merc_{n} = yes" for n in names)


def yes(name):
    return f"cwic_merc_{name} = yes"


CLIENT_LEDGER = dict(phase="cm_phase", days="cm_days", quote="cm_quote", escrow="cm_escrow", paid="cm_paid",
                     outcome="cm_outcome", money="currentMoney", serial="cm_serial", vendor="cm_vendor",
                     expected="cm_expected", present="cm_present", missing="cm_missing",
                     board="global.cm_board^num")
HOME_LEDGER = dict(funds="cm_funds", rep="cm_rep", wins="cm_wins", loyalty="cm_loyalty", morale="cm_morale",
                   exposure="cm_exposure", clients="cm_clients^num", staff="cm_staff", people="cm_status^num",
                   squads="cm_srole^num", st0="cm_status^0", st1="cm_status^1", out0="cm_out^0", out1="cm_out^1",
                   gear1="cm_gear^1", dmg1="cm_damage^1", reports="cm_log_job^num", money="currentMoney")

STAGE_A = [
    say("begin", "base game" if BASE else "CWIC"),
    # Founding asks for 25 political power; a new game starts with about 2.
    put(currentMoney=2) + "\nadd_political_power = 300" if BASE else "add_political_power = 300",
    flags("seat", enabled=yes("enabled"), full=yes("full"), economy="cwic_economy_enabled = yes",
          eligible=yes("eligible"), company=yes("has_company"), ai="is_ai = yes"),
    snap("seat_values", money="currentMoney", pp="political_power", capital="capital", thisid="THIS.id"),

    # 1. the registry of independent firms: first as the game's own start-up left it, then built here
    snap("registry_start", n="global.cm_open^num", o1="global.cm_open^1", busy="global.cm_busy^num",
         strength="global.cm_strength^num", sponsors="global.cm_sponsors^num", board="global.cm_board^num"),
    yes("registry"),
    snap("registry", n="global.cm_open^num", o1="global.cm_open^1", o2="global.cm_open^2", o3="global.cm_open^3",
         o4="global.cm_open^4", o5="global.cm_open^5", o6="global.cm_open^6", o7="global.cm_open^7",
         o8="global.cm_open^8", s5="global.cm_strength^5", s8="global.cm_strength^8"),

    # 2. founding
    yes("setup"),
    snap("setup", site="cm_site", quote="cm_quote", term="cm_term", firm="cm_firm", job="cm_job"),
    flags("found_gate", site_ok=yes("site_ok"), can_found=yes("can_found")),
    yes("establish_company"),
    flags("founded", company=yes("has_company"), based=yes("based"),
          sponsor_is_me="check_variable = { global.cm_sponsors^0 = THIS.id }",
          base_is_capital="check_variable = { cm_base = capital }"),
    snap("found", money="currentMoney", pp="political_power", base="cm_base", level="cm_level", funds="cm_funds",
         staff="cm_staff", staff_cap="cm_staff_cap", squad_cap="cm_squad_cap", people="cm_status^num",
         squads="cm_srole^num", gear1="cm_gear^1", gear2="cm_gear^2", gear3="cm_gear^3", payroll="cm_payroll",
         slots="cm_slots", sponsors="global.cm_sponsors^num", buildings="cm_building^num", b1="cm_building^1",
         b8="cm_building^8", lanes="cm_queue^num"),
    snap("found_site", coast="cm_coast", industry="cm_industry", air="cm_air", remote="cm_remote",
         sk1="cm_skill^1", sk2="cm_skill^2", sk3="cm_skill^3", sk4="cm_skill^4", sk5="cm_skill^5",
         sk6="cm_skill^6", construction="cm_construction", tuition="cm_tuition", price="cm_price"),
    snap("staff0", first="cm_first^0", last="cm_last^0", origin="cm_origin_id^0", age="cm_age^0",
         trust="cm_trust^0", face="cm_face^0", trait="cm_trait^0", task="cm_task^0", g1="cm_grade1^0",
         g2="cm_grade2^0", g3="cm_grade3^0", g4="cm_grade4^0", g5="cm_grade5^0", g6="cm_grade6^0"),
    snap("staff5", first="cm_first^5", last="cm_last^5", origin="cm_origin_id^5", face="cm_face^5",
         trait="cm_trait^5", g6="cm_grade6^5", lead0="cm_lead^0", lead1="cm_lead^1", role0="cm_srole^0",
         role1="cm_srole^1", xp0="cm_xp^0"),

    # 3. the list of own states
    yes("next_site"),
    snap("sites", n="cm_sites^num", site="cm_site", idx="cm_site_idx"),
    say("site_name", "[?cm_site.GetName]"),
    put(cm_site="capital"),

    # 4. a client posts training, the company signs, sixty days pass
    scope("MEX",
          yes("setup"),
          snap("client_before", money="currentMoney", pp="political_power"),
          put(currentMoney=5, cm_job=1, cm_grade=1),
          yes("quote"),
          flags("offer_gate", valid=yes("job_valid"), afford=yes("can_afford_contract"), field=yes("is_field")),
          yes("offer_contract"),
          snap("offered", **CLIENT_LEDGER)),
    put(cm_row=0, cm_s=0, cm_p=0, cm_load=1),
    yes("read_offer"),
    flags("read_gate", employer="has_variable = cm_employer"),
    scope("var:cm_employer", say("employer_is")),
    snap("read", seen="cm_seen", brief="cm_brief", fee="cm_fee", period="cm_period", risk="cm_risk", fit="cm_fit",
         preferred="cm_preferred", odds="cm_odds", injury="cm_injury", loss="cm_loss", leak="cm_leak",
         cost="cm_cost", vehicle="cm_selected_vehicle"),
    flags("sign_gate", ready=yes("ready"), free=yes("free_person"), can_sign=yes("can_sign")),
    yes("start_contract"),
    snap("signed_home", **HOME_LEDGER),
    scope("MEX",
          flags("signed_gate", provider_is_usa="check_variable = { cm_provider = USA.id }",
                active=yes("has_active_contract")),
          snap("signed", win="cm_win", wound="cm_wound", brk="cm_break", trace="cm_trace", overhead="cm_overhead",
               bound="cm_bound", officer="cm_officer", asset="cm_asset", **CLIENT_LEDGER),
          "for_loop_effect = {\n\tend = 59 value = mfx_k\n\tcwic_merc_tick = yes\n}",
          snap("ticked59", **CLIENT_LEDGER),
          yes("tick"),
          snap("settled", draw="cm_draw", hurt="cm_hurt", damaged="cm_damaged", detected="cm_detected",
               **CLIENT_LEDGER)),
    snap("settled_home", duty0="cm_duty^0", xp0="cm_xp^0", fat0="cm_fatigue^0", str0="cm_strength^0",
         rest0="cm_rest^0", r_job="cm_log_job^0", r_res="cm_log_result^0", r_paid="cm_log_paid^0",
         r_cost="cm_log_cost^0", income="cm_income", expenses="cm_expenses", **HOME_LEDGER),
    put(cm_log=0),
    say("report_country", "[?cm_log_country^0.GetName] / [?cm_log_country^cm_log.GetName]"),

    # 5. an invitation, then a recall by the sponsor
    scope("CAN",
          yes("setup"),
          put(currentMoney=5, cm_job=2, cm_grade=1),
          yes("quote"),
          yes("offer_contract"),
          yes("next_supplier"),
          flags("invite_gate", bidder="has_variable = cm_bidder",
                bidder_is_usa="check_variable = { cm_bidder = USA.id }"),
          "if = { limit = { check_variable = { cm_phase = 1 } has_variable = cm_bidder } set_variable = { cm_invite = cm_bidder } }",
          snap("invited", bidder_name="cm_bidder_name", bidder_rep="cm_bidder_rep", supplier="cm_supplier",
               **CLIENT_LEDGER)),
    put(cm_s=1, cm_p=1, cm_load=1),
    yes("find_offer"),
    flags("found_offer", employer="has_variable = cm_employer"),
    scope("var:cm_employer", say("found_employer_is"),
          flags("invite_match", invite_is_prev="check_variable = { cm_invite = PREV.id }",
                invite_is_usa="check_variable = { cm_invite = USA.id }")),
    snap("found_row", row="cm_row", brief="cm_brief", odds="cm_odds", cost="cm_cost"),
    flags("sign_gate2", ready=yes("ready"), free=yes("free_person"), can_sign=yes("can_sign")),
    yes("start_contract"),
    yes("next_client"),
    flags("recall_gate", target="has_variable = cm_recall_target"),
    snap("deployed_home", active_job="cm_active_job", active_team="cm_active_team", active_days="cm_active_days",
         **HOME_LEDGER),
    scope("CAN", snap("before_recall", **CLIENT_LEDGER)),
    scope("var:cm_recall_target", yes("end_contract")),
    scope("CAN", snap("after_recall", **CLIENT_LEDGER)),
    snap("recalled_home", **HOME_LEDGER),

    # 6. an independent firm
    scope("CAN",
          put(cm_job=3, cm_firm=3),
          yes("quote"),
          flags("firm_gate", available=yes("company_available"), valid=yes("job_valid"),
                afford=yes("can_afford_contract")),
          yes("offer_contract"),
          yes("hire_firm"),
          snap("hired", win="cm_win", veteran="cm_veteran", busy3="global.cm_busy^3",
               bal3="global.cm_balance^3", **CLIENT_LEDGER),
          "for_loop_effect = {\n\tend = 45 value = mfx_k\n\tcwic_merc_tick = yes\n}",
          snap("firm_settled", draw="cm_draw", busy3="global.cm_busy^3", bal3="global.cm_balance^3",
               str3="global.cm_strength^3", **CLIENT_LEDGER)),

    # 7. a field contract in a war: the formation must exist and be counted
    put(cm_level=3),
    scope("MEX",
          "declare_war_on = { target = GUA type = annex_everything }",
          put(currentMoney=5, cm_job=10, cm_grade=2),
          yes("quote"),
          flags("field_gate", war="has_war = yes", war_with_usa="has_war_with = USA", field=yes("is_field"),
                valid=yes("job_valid"), afford=yes("can_afford_contract"),
                over_cap="CWIC_has_exceeded_maximum_divisions = yes",
                capital_held="capital_scope = { is_controlled_by = PREV }"),
          snap("field_before", divisions="num_divisions", battalions="num_battalions",
               count="num_battalions_with_type@cm_detachment_2", **CLIENT_LEDGER),
          yes("offer_contract"),
          snap("field_offered", **CLIENT_LEDGER)),
    put(cm_s=1, cm_p=1, cm_load=1, cm_row=0),
    yes("read_offer"),
    scope("var:cm_employer", say("field_employer_is")),
    flags("field_sign_gate", ready=yes("ready"), free=yes("free_person"), can_sign=yes("can_sign"),
          war="has_war = yes"),
    yes("start_contract"),
    scope("MEX",
          flags("field_started", template='has_template = "CWIC - Contract Light"',
                provider_is_usa="check_variable = { cm_provider = USA.id }"),
          snap("field_started_values", divisions="num_divisions", battalions="num_battalions",
               count="num_battalions_with_type@cm_detachment_2", veteran="cm_veteran", **CLIENT_LEDGER),
          yes("tick"),
          snap("field_tick1", count="num_battalions_with_type@cm_detachment_2", **CLIENT_LEDGER)),
    snap("field_home", **HOME_LEDGER),

    # 7b. the enemy hires an independent firm for the same grade: two formations with one unit id
    scope("GUA",
          yes("setup"),
          put(currentMoney=5, cm_job=10, cm_grade=2, cm_firm=1),
          yes("quote"),
          flags("rival_gate", war="has_war = yes", available=yes("company_available"), valid=yes("job_valid"),
                afford=yes("can_afford_contract"), over_cap="CWIC_has_exceeded_maximum_divisions = yes"),
          snap("rival_before", divisions="num_divisions", count="num_battalions_with_type@cm_detachment_2"),
          yes("offer_contract"),
          yes("hire_firm"),
          flags("rival_started", template='has_template = "CWIC - Contract Light"'),
          snap("rival_started_values", divisions="num_divisions",
               count="num_battalions_with_type@cm_detachment_2", veteran="cm_veteran", **CLIENT_LEDGER)),
    scope("MEX", snap("field_beside_rival", divisions="num_divisions",
                      count="num_battalions_with_type@cm_detachment_2")),
    "set_global_flag = mfx_a",
    say("stageA", "complete"),
]

STAGE_B = [
    say("day2"),
    scope("MEX",
          flags("day2_gate", template='has_template = "CWIC - Contract Light"', war="has_war = yes",
                war_with_usa="has_war_with = USA"),
          snap("day2_field", divisions="num_divisions", count="num_battalions_with_type@cm_detachment_2",
               **CLIENT_LEDGER)),
    # the rival's formation leaves first: the other client's formation must stay
    scope("GUA",
          snap("rival_day2", divisions="num_divisions", count="num_battalions_with_type@cm_detachment_2",
               **CLIENT_LEDGER),
          yes("end_contract"),
          flags("rival_closed", template='has_template = "CWIC - Contract Light"'),
          snap("rival_closed_values", divisions="num_divisions",
               count="num_battalions_with_type@cm_detachment_2", busy1="global.cm_busy^1", **CLIENT_LEDGER)),
    scope("MEX",
          flags("field_after_rival", template='has_template = "CWIC - Contract Light"'),
          snap("field_after_rival_values", divisions="num_divisions",
               count="num_battalions_with_type@cm_detachment_2"),
          # renewal in the last month
          put(cm_days=31),
          yes("tick"),
          yes("renew"),
          snap("renewed", **CLIENT_LEDGER),
          yes("end_contract"),
          flags("field_closed", template='has_template = "CWIC - Contract Light"'),
          snap("field_closed_values", divisions="num_divisions",
               count="num_battalions_with_type@cm_detachment_2", **CLIENT_LEDGER)),
    snap("field_closed_home", xp1="cm_xp^1", fat1="cm_fatigue^1", **HOME_LEDGER),

    # 8. housekeeping of the company
    yes("monthly_company"),
    snap("month", payroll="cm_payroll", arrears="cm_arrears", last_in="cm_last_in", last_out="cm_last_out",
         **HOME_LEDGER),
    put(cm_source=1, cm_dept=2),
    call("costs", "recruit"),
    snap("recruited", new="cm_new", tuition="cm_tuition", trait="cm_trait^cm_new", **HOME_LEDGER),
    put(cm_role=5, cm_p="cm_new"),
    yes("form_squad"),
    snap("squad_raised", role2="cm_srole^2", lead2="cm_lead^2", squad_cap="cm_squad_cap", **HOME_LEDGER),
    put(cm_fac=2),
    call("costs", "construct"),
    snap("build_started", q0="cm_queue^0", left0="cm_left^0", construction="cm_construction", funds="cm_funds"),
    call("progress", "progress", "progress"),
    snap("build_done", q0="cm_queue^0", left0="cm_left^0", b2="cm_building^2"),
    tmp(cm_type=8, cm_delta=2),
    yes("add_equipment"),
    snap("fleet", gear8="cm_gear^8", machines="cm_machine^num", type0="cm_machine^0", nick0="cm_nickname^0",
         cond0="cm_condition^0"),
    call("auto", "recalculate"),
    snap("skills", sk1="cm_skill^1", sk2="cm_skill^2", sk3="cm_skill^3", sk4="cm_skill^4", sk5="cm_skill^5",
         sk6="cm_skill^6", payroll="cm_payroll", slots="cm_slots"),
    put(cm_project=6, cm_result=1),
    yes("license"),
    flags("licensed", bonus="has_tech_bonus = { category = motorized_equipment }"),
    snap("licensed_values", tech6="cm_tech^6", project="cm_project", result="cm_result"),
    yes("split"),
    snap("split", firms="global.cm_open^num", founder9="global.cm_founder^9", str9="global.cm_strength^9",
         **HOME_LEDGER),
    say("split_founder", "[?global.cm_founder^9.GetName]"),

    # 9. the unattended paths, run once by hand so a script fault shows in error.log
    scope("MEX", call("campaigns", "ai_month", "ai_week")),
    scope("FRA", call("setup", "campaigns", "ai_month", "ai_week")),
    scope("SAU", call("setup", "campaigns")),
    scope("MAL", call("setup", "campaigns")),
    "" if BASE else scope("DOC", call("setup", "campaigns")),
    snap("board_end", board="global.cm_board^num", ai="global.cm_ai_count", sponsors="global.cm_sponsors^num"),
    "set_global_flag = mfx_b",
    say("stageB", "complete"),
]

STAGE_C = [
    scope("MEX",
          flags("day3_gate", template='has_template = "CWIC - Contract Light"'),
          snap("day3", divisions="num_divisions", count="num_battalions_with_type@cm_detachment_2",
               **CLIENT_LEDGER)),
    snap("day3_home", **HOME_LEDGER),
    "set_global_flag = mfx_c",
    say("done", "complete"),
]


def effect(name, body):
    inner = "\n".join(part for part in body if part).replace("\n", "\n\t")
    return f"{name} = {{\n\t{inner}\n}}\n"


if __name__ == "__main__":
    head = "# Generated by _tools/mercenaries/fixture.py. A test fixture: not part of the mod.\n"
    files = {
        "common/scripted_effects/zz_cwic_merc_fixture_effects.txt":
            head + effect("cwic_mfx_a", STAGE_A) + effect("cwic_mfx_b", STAGE_B) + effect("cwic_mfx_c", STAGE_C),
        # One stage a day, the latest first, so each daily call runs exactly one of them.
        "common/on_actions/zz_cwic_merc_fixture_on_actions.txt":
            head + "on_actions = {\n\ton_daily = {\n\t\teffect = {\n"
            "\t\t\tif = {\n\t\t\t\tlimit = { tag = USA has_global_flag = mfx_b NOT = { has_global_flag = mfx_c } }\n"
            "\t\t\t\tcwic_mfx_c = yes\n\t\t\t}\n"
            "\t\t\telse_if = {\n\t\t\t\tlimit = { tag = USA has_global_flag = mfx_a NOT = { has_global_flag = mfx_b } }\n"
            "\t\t\t\tcwic_mfx_b = yes\n\t\t\t}\n"
            "\t\t\telse_if = {\n\t\t\t\tlimit = { tag = USA NOT = { has_global_flag = mfx_a } }\n"
            "\t\t\t\tcwic_mfx_a = yes\n\t\t\t}\n"
            "\t\t}\n\t}\n}\n",
        "descriptor.mod": f'name="CWIC Mercenary Fixture"\nversion="1"\ndependencies={{\n\t"{COPY_NAME}"\n}}\n',
    }
    copied = 0
    if not BASE:
        # The isolated profile holds other descriptors with the mod's own name (other runs' copies), and the
        # game then loads only the first of them. This run's copy of the mod gets a name nothing else uses.
        lines = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig").splitlines()
        lines = [line for line in lines if not line.strip().startswith(("path", "name"))]
        base = "\n".join([f'name="{COPY_NAME}"'] + lines + [f'path="{COPY.as_posix()}"']) + "\n"
        (PROFILE / "mod" / "CWIC_Merc_Base.mod").write_bytes(base.encode("utf-8"))
    if BASE:
        files["descriptor.mod"] = 'name="CWIC Mercenary Probe"\nversion="1"\n'
        files["common/scripted_triggers/zz_cwic_merc_probe_stubs.txt"] = STUB_TRIGGERS
        files["common/scripted_effects/zz_cwic_merc_probe_stubs.txt"] = STUB_EFFECTS
        # The game's own category list with the one category the contract battalions name.
        tags = (ENGINE / "common/unit_tags/00_categories.txt").read_text(encoding="utf-8-sig")
        cut = tags.rindex("}")
        files["common/unit_tags/00_categories.txt"] = tags[:cut] + "\tcategory_mercenary\n}\n"
        if TARGET.exists():
            shutil.rmtree(TARGET)
        sources = list((MOD / "common").glob("*/*Mercenaries*.txt"))
        sources += [MOD / "common/decisions/categories/CWIC_Mercenaries.txt", MOD / "events/CWIC_Mercenaries.txt",
                    MOD / "events/CWIC_Mercenaries_orders.txt", MOD / "interface/CWIC_Mercenaries_register.gui",
                    MOD / "interface/CWIC_Mercenaries.gfx", MOD / "localisation/english/CWIC_Mercenaries_l_english.yml"]
        sources += list((MOD / "gfx/interface/cwic_mercenaries").glob("*.dds"))
        for source in sources:
            dest = TARGET / source.relative_to(MOD)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
            copied += 1
    for rel, text in files.items():
        path = TARGET / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    descriptor = files["descriptor.mod"] + 'path="' + TARGET.as_posix() + '"\n'
    name = "CWIC_Merc_Probe.mod" if BASE else "CWIC_Merc_Fixture.mod"
    (PROFILE / "mod" / name).write_bytes(descriptor.encode("utf-8"))
    if copied:
        print("copied", copied, "mercenary files from the mod")
    checks = sum(text.count(TAG + "|") for text in files.values())
    print("fixture written to", TARGET, "with", checks, "log lines")
