"""Write a short, deliberately accelerated integration scenario to a test overlay."""
import argparse
from pathlib import Path

REPUBLICS = "EST LIT LAT RUS UZB MOL UKR BLR ARM TMS TAJ KAZ KYR GEO AZR".split()


def event(tag, ident):
    return f"{tag} = {{ country_event = {ident} }}"


def render():
    days = {}
    def probe(day, label, test):
        days.setdefault(day, []).append(
            f'if = {{ limit = {{ {test} }} log = "CWIC80_SCENARIO|{label}|PASS" }} '
            f'else = {{ log = "CWIC80_SCENARIO|{label}|FAIL" }}')

    def act(day, *effects):
        days.setdefault(day, []).extend(effects)

    probe(2, "observer", "cwic_started_from_1980_bookmark = yes is_historical_focus_on = yes NOT = { any_country = { is_ai = no } }")
    act(2, event("SOV","cwic80_chernobyl.1"))
    act(3, event("SOV","cwic80_chernobyl.2"))
    act(4, event("SOV","cwic80_chernobyl.3"))
    act(5, event("SOV","cwic80_chernobyl.4"))
    probe(6, "disaster", "has_global_flag = cwic80_delayed_bulletin has_global_flag = cwic80_pripyat_evacuated has_global_flag = cwic80_accident_acknowledged has_global_flag = cwic80_recovery_funded 193 = { has_dynamic_modifier = { modifier = cwic80_exclusion_district } }")
    act(6, "SOV = { "+" ".join(f"cwic80_seat_{tag} = yes" for tag in REPUBLICS)+" }")
    for i,tag in enumerate(REPUBLICS,20):
        probe(7, "seat_"+tag, f"{tag} = {{ is_subject_of = SOV }}")
        act(7, event(tag, f"cwic80_union.{i}"))
    probe(8, "capitals", "219 = { is_owned_by = SOV } 653 = { is_owned_by = RUS } 193 = { is_owned_by = UKR }")
    act(8, event("RUS","cwic80_russia.12"))
    act(9, event("RUS","cwic80_russia.13"))
    act(10, event("RUS","cwic80_union.4"))
    act(11, "SOV = { set_global_flag = cwic_ut_talks set_global_flag = cwic_ut_russia_out cwic_ut_dissolve = yes }")
    for tag in REPUBLICS:
        probe(12, "independent_"+tag, f"country_exists = {tag} {tag} = {{ is_subject = no has_country_flag = cwic80_sovereignty }}")
    probe(12, "settlement", 'NOT = { country_exists = SOV } RUS = { owns_state = 219 has_country_leader = { name = "Boris Yeltsin" ruling_only = yes } } UKR = { owns_state = 137 owns_state = 1037 owns_state = 193 } has_global_flag = Soviet_Dissolution')
    act(12, event("RUS","cwic80_russia.1"))
    act(13, event("RUS","cwic80_russia.3"))
    act(14, event("RUS","cwic80_russia.14"))
    probe(15, "yeltsin", 'RUS = { has_country_leader = { name = "Boris Yeltsin" ruling_only = yes } has_country_flag = cwic80_oath_1996 has_country_flag = cwic80_presidential_constitution }')
    act(15, event("RUS","RUS_FSB90.4"))
    act(16, event("RUS","cwic80_russia.5"))
    act(17, event("RUS","cwic80_russia.6"))
    probe(18, "acting", 'RUS = { has_country_leader = { name = "Vladimir Putin" ruling_only = yes } has_country_flag = cwic80_acting_president has_focus_tree = cwic80_russian_mandate }')
    act(18, event("RUS","cwic80_russia.7"))
    act(19, event("RUS","cwic80_russia.8"))
    probe(20, "first_term", "RUS = { has_country_flag = cwic80_first_term NOT = { has_country_flag = cwic80_acting_president } }")
    act(20, event("RUS","cwic80_russia.9"))
    act(21, event("RUS","cwic80_russia.10"))
    probe(22, "second_oath", 'RUS = { has_country_flag = cwic80_first_term_complete has_country_leader = { name = "Vladimir Putin" ruling_only = yes } }')
    act(22, 'log = "CWIC80_SCENARIO|END"')
    lines = ["on_actions = {", "\ton_daily_USA = {", "\t\teffect = {"]
    for day, effects in sorted(days.items()):
        lines += ["\t\t\tif = {", f"\t\t\t\tlimit = {{ NOT = {{ date < 1980.1.{day} }} date < 1980.1.{day+1} }}"]
        lines += ["\t\t\t\t"+a for a in effects]+["\t\t\t}"]
    return "\n".join(lines+["\t\t}","\t}","}",""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.write_text(render(), encoding="utf-8")

