"""Build an accelerated test overlay. Never install these actions in the playable mod."""
import argparse
from datetime import date, timedelta
from pathlib import Path

from native_scenario import REPUBLICS


def check_offices(day, probe):
    probe(day, "committee_defeated", "has_global_flag = cwic80_coup_failed")
    probe(day, "cabinet", "has_global_flag = cwic_ut_cabinet_ready")
    probe(day, "russian_ballot", "RUS = { has_country_flag = cwic80_yeltsin_elect_1991 }")
    probe(day, "russian_party", "RUS = { has_government = conservative }")
    probe(day, "russian_oath", "RUS = { has_country_flag = cwic80_russian_president }")
    probe(day, "russian_president", 'RUS = { has_country_leader = { name = "Boris Yeltsin" ruling_only = yes } }')
    act_log = 'log = "CWIC_UT_TEST|offices|SOV=[SOV.GetLeader]|RUS=[RUS.GetLeader]"'
    return act_log


def long_campaign(act, probe):
    # Use the long campaign's own cabinet, coup and closing events. Calendar
    # gates alone are accelerated, with the historical AI picking actual votes.
    probe(2, "long_start", "cwic_started_from_1949_bookmark = yes is_historical_focus_on = yes")
    act(2, "SOV = { set_global_flag = CWIC_russia_sovereign cwic_ut_long_campaign = yes }")
    probe(3, "long_seats", " ".join(f"{tag} = {{ cwic_ut_delegate = yes }}" for tag in REPUBLICS))
    act(3, "RUS = { country_event = cwic80_russia.12 }")
    act(4, "RUS = { country_event = cwic80_russia.13 } SOV = { country_event = SOV_August_Coup.1 }")
    act(8, check_offices(8, probe))
    act(8, "SOV = { cwic_ut_baltic_recognition = yes cwic_ut_choose_draft = yes }")
    probe(9, "draft", "has_global_flag = cwic_ut_text NOT = { has_global_flag = Soviet_Dissolution }")
    act(9, "SOV = { cwic_ut_call_votes = yes }")
    probe(10, "final_exit", "has_global_flag = cwic_ut_russia_out NOT = { has_global_flag = cwic_ut_emergency }")
    act(10, "SOV = { country_event = cwic_collapse.101 }")
    act(11, "SOV = { cwic_ut_founding_tick = yes }")
    probe(13, "residual_command", "RUS = { num_divisions > 0 }")
    probe(13, "historical_breakup", "has_global_flag = Soviet_Dissolution NOT = { country_exists = SOV } "
          "UKR = { is_subject = no owns_state = 137 owns_state = 1037 } RUS = { owns_state = 219 }")
    probe(14, "successors", " ".join(f"{tag} = {{ exists = yes is_subject = no }}" for tag in REPUBLICS))
    probe(15, "ledger", "has_global_flag = cwic_ut_booked NOT = { has_global_flag = cwic_ut_rescue } "
          "RUS = { has_country_flag = cwic80_cis_signatory } UKR = { has_country_flag = cwic_ut_heir }")
    act(15, 'set_country_flag = ut_test_complete log = "CWIC_UT_TEST|END"')


def render(start=1980, extra_checks=None):
    days = {}

    def act(day, effect):
        days.setdefault(day, []).append(effect)

    def probe(day, name, test):
        act(day, f'if = {{ limit = {{ {test} }} log = "CWIC_UT_TEST|{name}|PASS" }} '
                 f'else = {{ log = "CWIC_UT_TEST|{name}|FAIL" }}')

    if start == 1949:
        long_campaign(act, probe)
    else:
        act(2, "SOV = { " + " ".join(f"cwic80_seat_{tag} = yes" for tag in REPUBLICS)
            + " cwic_ut_open_talks = yes }")
        probe(3, "seats", " ".join(f"{tag} = {{ cwic_ut_delegate = yes }}" for tag in REPUBLICS))
        act(3, "RUS = { country_event = cwic80_russia.12 }")
        act(4, "RUS = { country_event = cwic80_russia.13 } SOV = { country_event = cwic80_union.2 }")
        act(8, check_offices(8, probe))
        # Inject the first two legislature votes to force a nonhistorical shortfall.
        act(8, "set_global_flag = cwic_ut_federal set_global_flag = cwic_ut_text "
            "set_global_flag = cwic_ut_voting RUS = { set_country_flag = cwic_ut_signed } "
            "BLR = { set_country_flag = cwic_ut_signed } "
            "SOV = { cwic_ut_deadline = yes cwic_ut_founding_tick = yes }")
        probe(9, "shortfall", "has_global_flag = cwic_ut_emergency check_variable = { global.cwic_ut_signatures = 2 }")
        act(10, "KAZ = { set_country_flag = cwic_ut_signed } SOV = { cwic_ut_founding_tick = yes }")
        probe(11, "federation", "cwic_ut_live = yes check_variable = { global.cwic_ut_members = 3 } "
              "RUS = { has_autonomy_state = autonomy_cwic_federal } "
              "UKR = { is_subject = no owns_state = 1037 has_country_flag = cwic_ut_claim }")
        act(12, "KAZ = { cwic_ut_depart = yes }")
        probe(13, "rescue", "has_global_flag = cwic_ut_rescue KAZ = { is_subject = no }")
        act(13, "KAZ = { cwic_ut_apply = yes }")
        act(14, "BLR = { set_country_flag = cwic_ut_aye set_country_flag = cwic_ut_cast } "
            "SOV = { cwic_ut_poll_tick = yes }")
        probe(15, "one_vote", "has_global_flag = cwic_ut_rescue has_global_flag = cwic_ut_poll")
        act(15, "RUS = { set_country_flag = cwic_ut_aye set_country_flag = cwic_ut_cast } "
            "SOV = { cwic_ut_poll_tick = yes }")
        probe(16, "readmission", "NOT = { has_global_flag = cwic_ut_rescue } "
              "KAZ = { cwic_ut_member_now = yes } check_variable = { global.cwic_ut_members = 3 }")
        act(17, "set_global_flag = cwic_ut_fleet_pending SOV = { cwic_ut_fleet_settle = yes cwic_ut_fleet_settle = yes }")
        probe(18, "fleet", "UKR = { has_idea = UKR_black_sea_fleet_accord } has_global_flag = CIS_black_sea_fleet_partitioned")
        act(19, 'if = { limit = { RUS = { is_in_faction_with = SOV } } log = "CWIC_UT_TEST|shared_command" }')
        act(19, "RUS = { cwic_ut_depart = yes }")
        probe(21, "residual_command", "RUS = { num_divisions > 0 }")
        probe(21, "handover", "has_global_flag = Soviet_Dissolution NOT = { country_exists = SOV } "
              "RUS = { owns_state = 219 has_idea = RUS_sevastopol_naval_lease } "
              "UKR = { NOT = { has_country_flag = cwic_ut_heir } } KAZ = { is_subject = no }")
        for day in (23, 25, 28, 31):
            probe(day, f"post_{day}", "RUS = { exists = yes owns_state = 219 } NOT = { country_exists = SOV }")
        probe(34, "next_month", "has_global_flag = cwic_ut_booked RUS = { exists = yes } "
              "NOT = { has_global_flag = cwic_ut_renewed } NOT = { has_global_flag = cwic_ut_rescue }")
        act(34, 'set_country_flag = ut_test_complete log = "CWIC_UT_TEST|END"')
    if extra_checks:
        extra_checks(start, act, probe)
    result = ["on_actions = {", "\ton_daily_USA = {", "\t\teffect = {"]
    for day, cmds in sorted(days.items()):
        when = (date(1980, 1, 1) if start == 1980 else date(1949, 5, 23)) + timedelta(days=day-1)
        tomorrow = when + timedelta(days=1)
        result += ["\t\t\tif = {", f"\t\t\t\tlimit = {{ NOT = {{ date < {when:%Y.%m.%d} }} date < {tomorrow:%Y.%m.%d} }}"]
        result += ["\t\t\t\t"+cmd for cmd in cmds]+["\t\t\t}"]
    return "\n".join(result+["\t\t}", "\t}", "}", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", choices=(1949,1980), type=int, default=1980)
    args = parser.parse_args()
    args.output.write_text(render(args.start), encoding="utf-8")
