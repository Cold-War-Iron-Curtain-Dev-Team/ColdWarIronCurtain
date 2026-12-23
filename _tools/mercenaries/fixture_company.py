"""Write the hands-off proof of the company's own business: a test mod that needs no click.

    python -B _tools/mercenaries/fixture_company.py

Not part of the mod. It depends on the isolated copy of CWIC (see fixture.py). On the first day
of a new game, in the United States' daily on_action, it founds a company for each of five
countries (one of each family of papers), runs every effect the decisions of Stage 1b call and
writes one line a check to game.log, each starting CWIC_MERCFX|own. It also writes each paper
of the company's own business (30 to 35, and 9) as the game prints it for that country: title,
text with every live value filled in, and the option labels. The page itself (frame, fit,
buttons) is not shown this way; fixture_papers.py is for that.
On the second day it looks again at the flags that are set for a number of days.
Enable mod/CWIC_Merc_Base.mod and mod/CWIC_Merc_Company.mod; system.log must say
"Active Mod Count: 2". The run is complete at the line CWIC_MERCFX|own_done.
"""
import re

from fixture import COPY, COPY_NAME, MOD, PROFILE, TAG, call, effect, flags, put, say, scope, snap, tmp, yes

TARGET = COPY.parent / "merc-company"
COUNTRIES = ["USA", "MEX", "FRA", "SOV", "ENG"]       # American, general, French, Soviet, British (general here)
PAPERS = [30, 31, 32, 33, 34, 35, 9]

LEDGER = dict(funds="cm_funds", staff="cm_staff", cap="cm_staff_cap", people="cm_status^num", squads="cm_srole^num",
              squad_cap="cm_squad_cap", level="cm_level", loyalty="cm_loyalty", form="cm_charter",
              director="cm_director", lane0="cm_queue^0", left0="cm_left^0", arms="cm_gear^1", kits="cm_gear^2",
              kits_damaged="cm_damage^2", project="cm_project", work="cm_work")
GATES = dict(company=yes("has_company"), based=yes("based"), moving="has_country_flag = cm_moving",
             board_sat="has_country_flag = cm_board_sat", reformed="has_country_flag = cm_reform")


def printed(n):
    """Log paper n as this country reads it."""
    return f'log = "{TAG}|own_paper|{n}|[THIS.GetTag]|[mfo_t{n}]|[mfo_d{n}]|OPTIONS: [mfo_o{n}]"'


def texts():
    """Scripted texts that pick each paper's title and text as its event does, and join its option labels."""
    out = []
    source = "".join((MOD / "events" / name).read_text(encoding="utf-8-sig")
                     for name in ("CWIC_Mercenaries.txt", "CWIC_Mercenaries_orders.txt"))
    for n in PAPERS:
        start = source.index(f"\tid = cwic_merc.{n}\n")
        block = source[start:source.find("\ncountry_event = {", start)]
        for field in ("title", "desc"):
            picks = re.findall(field + r" = \{\n\t\ttext = (\S+)\n\t\ttrigger = \{ (.*) \}\n\t\}", block)
            assert picks, (n, field)
            rows = "".join(f"\ttext = {{ trigger = {{ {test} }} localization_key = {key} }}\n" for key, test in picks)
            out.append(f"defined_text = {{\n\tname = mfo_{field[0]}{n}\n{rows}}}\n")
        names = re.findall(r"\tname = (cwic_merc\.\d+\.\w+)\n", block)
        assert names, n
        # One text a label, then one that joins them: a text holds one key.
        for k, key in enumerate(names):
            out.append(f"defined_text = {{\n\tname = mfo_o{n}_{k}\n\ttext = {{ localization_key = {key} }}\n}}\n")
        joined = " / ".join(f"[mfo_o{n}_{k}]" for k in range(len(names)))
        out.append(f"defined_text = {{\n\tname = mfo_o{n}\n\ttext = {{ localization_key = mfo_o{n}_all }}\n}}\n")
        LOC[f"mfo_o{n}_all"] = joined
    return "".join(out)


LOC = {}

# The same company as fixture_papers.py grows: two classes up, money, works, tours served, a damaged lot.
GROWN = "\n".join([
    put(cm_funds=120, cm_level=3, cm_rep=45), "set_variable = { cm_building^1 = 3 }",
    "set_variable = { cm_building^4 = 1 }", "set_variable = { cm_building^8 = 1 }",
    *[f"set_variable = {{ cm_duty^{i} = {tours} }}" for i, tours in enumerate((2, 1, 3, 1))],
    "add_to_variable = { cm_gear^2 = 1 }", "set_variable = { cm_damage^2 = 1 }",
    call("capacity", "recalculate", "costs", "d_bars")])

# How the engine treats a flag set for a number of days, with and without a value, on the day it is set.
FLAG_TEST = "\n".join([
    "set_country_flag = { flag = mfo_days days = 30 }",
    "set_country_flag = { flag = mfo_days_value days = 30 value = 1 }",
    "set_country_flag = mfo_plain",
    flags("own_flags", days="has_country_flag = mfo_days", days_value="has_country_flag = mfo_days_value",
          plain="has_country_flag = mfo_plain", never="has_country_flag = mfo_never",
          days_block="has_country_flag = { flag = mfo_days days < 5 }",
          days_value_block="has_country_flag = { flag = mfo_days_value days < 5 }"),
    "set_global_flag = { flag = mfo_world_days days = 30 }",
    "set_global_flag = { flag = mfo_world_days_value days = 30 value = 1 }",
    flags("own_world_flags", days="has_global_flag = mfo_world_days", days_value="has_global_flag = mfo_world_days_value")])

COMPANY = [
    "add_political_power = 300",
    "if = {\n\tlimit = { check_variable = { currentMoney < 1 } }\n\tset_variable = { currentMoney = 1 }\n}",
    yes("setup"), yes("today"),
    put(cm_pick=2), yes("d_found"), GROWN,
    flags("own_gates", **GATES), snap("own_start", **LEDGER),
    say("own_name", "[CM_company] | [CM_director] | [?cm_base.GetName] | [CM_form_now]"),

    # The recruiting board, an engagement, the board's thirty days.
    yes("d_board"), snap("own_board", open0="cm_c_open^0", open1="cm_c_open^1", open2="cm_c_open^2", left="cm_c_left",
                         tuition="cm_tuition"),
    say("own_candidates", "[CM_c1_line] / [CM_c2_line] / [CM_c3_line] / [CM_board_note]"),
    printed(30),
    put(cm_pick=1), yes("d_hire"), snap("own_hired", new="cm_new", open0="cm_c_open^0", **LEDGER),
    flags("own_board_flag", board_sat="has_country_flag = cm_board_sat"),

    # The promotion board and one step.
    yes("d_promotions"), snap("own_due", pr1="cm_pr1", pr2="cm_pr2", pr3="cm_pr3", pr4="cm_pr4", g1="cm_prg1"),
    printed(31),
    "set_variable = { mfo_file = cm_pr1 }",
    put(cm_pick=1), yes("d_promote"), snap("own_promoted", file="mfo_file", rank="cm_rank^mfo_file", funds="cm_funds"),

    # The squads: the staff's plan for infantry, then a new squad of light infantry.
    put(cm_pick=1), yes("d_squad_plan"), snap("own_plan", mode="cm_sq_mode", p="cm_sq_p", s="cm_sq_s", arm="cm_arm"),
    tmp(cmt_trade=1) + "\n" + flags("own_trade", light=yes("d_trade_offered")),
    tmp(cmt_trade=8) + "\n" + flags("own_trade_air", aviation=yes("d_trade_offered")),
    printed(35),
    put(cm_pick=1), yes("d_squad"), snap("own_squad", squads="cm_srole^num", funds="cm_funds", role2="cm_srole^2"),
    yes("d_drill"), snap("own_drill", funds="cm_funds", xp0="cm_xp^0", xp1="cm_xp^1", xp2="cm_xp^2",
                         fat0="cm_fatigue^0", fat1="cm_fatigue^1", fat2="cm_fatigue^2"),

    # The works, the stores, the workshop.
    tmp(cmt_fac=2) + "\n" + flags("own_can_build", barracks=yes("d_can_build"), crew=yes("d_crew_free")),
    tmp(cmt_fac=9) + "\n" + flags("own_can_build_air", air=yes("d_can_build"), heli="has_tech = early_helicopter"),
    put(cm_pick=2), yes("d_build"), snap("own_built", **LEDGER),
    tmp(cmt_kit=6) + "\n" + flags("own_hold", carriers=yes("d_can_hold")),
    tmp(cmt_kit=8) + "\n" + flags("own_hold_air", helicopters=yes("d_can_hold")),
    put(cm_pick=1), yes("d_buy"), snap("own_bought", **LEDGER),
    yes("d_repair"), snap("own_repaired", **LEDGER),
    put(cm_program=2) + "\n" + flags("own_can_fund", winches=yes("d_can_fund")),
    put(cm_pick=2), yes("d_fund"), snap("own_funded", **LEDGER),

    # A design that has passed its trial, kept for the company.
    put(cm_project=6, cm_result=1), printed(9),
    put(cm_pick=1), yes("d_design"), snap("own_design", tech6="cm_tech^6", result="cm_result", project="cm_project",
                                         funds="cm_funds"),

    # The director and the form.
    yes("d_ask_director"), snap("own_names", dc1="cm_dc1", dc2="cm_dc2", dc3="cm_dc3", director="cm_director"),
    printed(34),
    put(cm_pick=1), yes("d_appoint"), snap("own_appointed", director="cm_director", funds="cm_funds",
                                          loyalty="cm_loyalty"),
    printed(33),
    put(cm_pick=3), yes("d_reform"), snap("own_reformed", form="cm_charter", funds="cm_funds", loyalty="cm_loyalty"),
    flags("own_reform_flag", reformed="has_country_flag = cm_reform"),

    # The register's lists.
    put(cm_pick=3), yes("d_page"), yes("d_register_lists"),
    snap("own_register", page="cm_reg_page", staff="cm_reg_staff^num", gone="cm_reg_gone^num",
         squads="cm_reg_squads^num", fleet="cm_reg_fleet^num", reports="cm_reg_reports^num"),

    # The survey and the move come last: a move closes the office for thirty days.
    yes("d_survey"), snap("own_survey", sites="cm_sv^num", coast="cm_coast", industry="cm_industry", air="cm_air",
                          remote="cm_remote"),
    say("own_sites", "[CM_sv1_line] / [CM_sv2_line] / [CM_sv3_line] / [CM_sv4_line]"),
    printed(32),
    put(cm_pick=1), yes("d_move"),
    flags("own_moved", **GATES), snap("own_after_move", **LEDGER),
    say("own_base", "[?cm_base.GetName]"),
    tmp(cmt_fac=3) + "\n" + flags("own_build_while_moving", training=yes("d_can_build")),
]

DAY_ONE = [say("own_begin", "CWIC"), FLAG_TEST] + [scope(tag, *COMPANY) for tag in COUNTRIES] + [
    "set_global_flag = mfo_a", say("own_day1", "complete")]
DAY_TWO = [
    flags("own_flags_day2", days="has_country_flag = mfo_days", days_value="has_country_flag = mfo_days_value",
          plain="has_country_flag = mfo_plain"),
    *[scope(tag, flags("own_gates_day2", **GATES)) for tag in COUNTRIES],
    "set_global_flag = mfo_b", say("own_done", "complete")]


if __name__ == "__main__":
    head = "# Generated by _tools/mercenaries/fixture_company.py. A test fixture: not part of the mod.\n"
    scripted = head + texts()
    files = {
        "common/scripted_effects/zz_cwic_merc_company_effects.txt":
            head + effect("cwic_mfo_a", DAY_ONE) + effect("cwic_mfo_b", DAY_TWO),
        "common/on_actions/zz_cwic_merc_company_on_actions.txt":
            head + "on_actions = {\n\ton_daily = {\n\t\teffect = {\n"
            "\t\t\tif = {\n\t\t\t\tlimit = { tag = USA has_global_flag = mfo_a NOT = { has_global_flag = mfo_b } }\n"
            "\t\t\t\tcwic_mfo_b = yes\n\t\t\t}\n"
            "\t\t\telse_if = {\n\t\t\t\tlimit = { tag = USA NOT = { has_global_flag = mfo_a } }\n"
            "\t\t\t\tcwic_mfo_a = yes\n\t\t\t}\n"
            "\t\t}\n\t}\n}\n",
        "common/scripted_localisation/zz_cwic_merc_company.txt": scripted,
        "localisation/english/zz_cwic_merc_company_l_english.yml":
            "\ufeffl_english:\n" + "".join(f' {key}: "{text}"\n' for key, text in LOC.items()),
        "descriptor.mod": f'name="CWIC Mercenary Company Fixture"\nversion="1"\ndependencies={{\n\t"{COPY_NAME}"\n}}\n',
    }
    for old in sorted(TARGET.rglob("*"), reverse=True) if TARGET.exists() else []:
        if old.is_file():
            old.unlink()
    for rel, text in files.items():
        path = TARGET / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    lines = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig").splitlines()
    lines = [line for line in lines if not line.strip().startswith(("path", "name"))]
    base = "\n".join([f'name="{COPY_NAME}"'] + lines + [f'path="{COPY.as_posix()}"']) + "\n"
    (PROFILE / "mod" / "CWIC_Merc_Base.mod").write_bytes(base.encode("utf-8"))
    (PROFILE / "mod" / "CWIC_Merc_Company.mod").write_bytes(
        (files["descriptor.mod"] + 'path="' + TARGET.as_posix() + '"\n').encode("utf-8"))
    checks = sum(text.count(TAG + "|") for text in files.values())
    print("company fixture written to", TARGET, "with", checks, "log lines for", ", ".join(COUNTRIES))
