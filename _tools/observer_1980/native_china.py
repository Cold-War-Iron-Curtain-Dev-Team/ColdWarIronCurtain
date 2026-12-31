"""Emit an accelerated China test into a disposable HOI4 overlay.

Use the normal matching bookmark and hands-off observer rules. This does not
change start dates. The local probe changes political state and is unsuitable
for a real campaign. Inspect CNTEST lines, not just the last scenario marker.
"""
import argparse
from pathlib import Path


def scenario(year, transfers=False):
    rows = []

    def add(label, condition, action=""):
        rows.append((label, condition, action))

    if year == 1949:
        add("before", "cn_mainland = no NOT = { has_country_flag = cn_ready } CHI = { has_idea = UN_Security_Council_Member_Perm }",
            "set_variable = { PRC_party_unity = 63 } set_variable = { PRC_party_discipline = 59 } "
            "set_country_flag = PRC_post_mao_hua PRC_80s_load_tree = yes cn_setup = yes")
        add("legacy", "has_country_flag = PRC_post_mao_hua NOT = { has_country_flag = PRC_post_mao_deng } "
            "NOT = { has_country_flag = cn_plenum } check_variable = { PRC_party_unity = 63 } "
            "check_variable = { PRC_party_discipline = 59 } CHI = { has_idea = UN_Security_Council_Member_Perm }",
            "set_variable = { cn_allies = 9 } cn_keep_hu = yes")
        add("backed", "has_country_flag = cn_hu_kept check_variable = { PRC_party_unity = 63 }",
            "set_variable = { cn_allies = 1 } cn_keep_hu = yes")
        add("isolated", "check_variable = { PRC_party_unity = 60 }",
            "set_variable = { cn_filled = 100 } cn_confidence = yes")
        add("majority", "check_variable = { cn_majority = 51 }",
            "set_variable = { cn_system = 4 } set_variable = { cn_structure = 3 } cn_powers = yes")
        add("charter", "check_variable = { cn_aut_Xinjiang = 2 } check_variable = { cn_aut_Jiangsu = 1 }",
            "set_country_flag = cn_convention cn_powers = yes")
        add("prepare", "has_country_flag = cn_preparations NOT = { has_country_flag = cn_term }")
    else:
        add("ready", "cn_mainland = yes has_country_flag = cn_ready has_idea = UN_Security_Council_Member_Perm "
            "CHI = { cn_island = yes cn_chiang = yes NOT = { has_idea = UN_Security_Council_Member_Perm } }",
            "cn_roll = yes")
        add("districts", "check_variable = { cn_size_Anhui = 2 } check_variable = { cn_size_Shanghai = 1 } "
            "check_variable = { cn_size_Jiangsu = 3 } check_variable = { cn_size_Guangdong > 3 }",
            "set_variable = { cn_filled = 90 } cn_confidence = yes")
        add("majority", "check_variable = { cn_majority = 46 }",
            "set_variable = { cn_system = 2 } set_country_flag = cn_polling cn_ballot = yes")
        add("ballot", "has_country_flag = cn_term check_variable = { cn_filled = cn_eligible } check_variable = { cn_majority > 30 }",
            "set_variable = { cn_support_Anhui = 100 } set_country_flag = cn_trial_Anhui cn_annual = yes")
        add("trial", "check_variable = { cn_trials > 0 }",
            "set_variable = { cn_system = 0 } set_variable = { cn_loyalty = 6 } set_variable = { PRC_party_unity = 90 } "
            "set_global_flag = cn_trade set_global_flag = cn_draft set_variable = { cn_treaty = 3 } "
            "set_variable = { cn_structure = 4 } set_variable = { cn_revision = 2 } set_country_flag = cn_signed "
            "set_variable = { cn_signed_version = 2 } CHI = { set_variable = { cn_treaty = 3 } set_variable = { cn_revision = 1 } "
            "set_country_flag = cn_signed set_variable = { cn_signed_version = 1 } set_variable = { cn_mandate = 5 } add_stability = 0.70 }")
        add("stale", "cn_signed_both = no",
            "CHI = { set_variable = { cn_revision = 2 } set_variable = { cn_signed_version = 2 } }")
        add("ratified", "cn_signed_both = yes", "cn_implement = yes")
        add("federated", "CHI = { is_subject_of = PRC owns_state = 593 has_government = centrist cn_chiang = yes } has_global_flag = cn_federated has_global_flag = cn_trade",
            "cn_roll = yes cn_supplementary = yes")
        add("supplement", "check_variable = { cn_filled = cn_eligible } has_country_flag = cn_external_593")
        if transfers:
            label, guard, _ = rows.pop()
            add(label, guard,
                "set_country_flag = cn_guarantee_HOK set_country_flag = cn_guarantee_MCA "
                "set_global_flag = PRC_HK_joint_declaration set_global_flag = PRC_MCA_joint_declaration "
                "HOK = { cn_before_autonomy = yes set_variable = { cn_opening_gov = cn_local_government } } "
                "MCA = { cn_before_autonomy = yes set_variable = { cn_opening_gov = cn_local_government } } "
                "cn_handover_HOK = yes cn_handover_MCA = yes")
            add("ports", "HOK = { is_subject_of = PRC check_variable = { cn_local_government = cn_opening_gov } } "
                "MCA = { is_subject_of = PRC check_variable = { cn_local_government = cn_opening_gov } }")
    script = ["on_actions = {", "  on_daily_PRC = {", "    effect = {"]
    for index, (label, guard, action) in enumerate(rows):
        day = 24+index if year == 1949 else 3+index
        month = 5 if year == 1949 else 1
        before = []
        if label == "ports":
            before.append("        HOK = { cn_before_autonomy = yes } MCA = { cn_before_autonomy = yes }")
            action = 'log = "CNTEST|after|[CHI.GetLeader] [HOK.GetLeader] [MCA.GetLeader] [PRC.GetLeader] [?cn_filled] [?cn_eligible]" set_country_flag = cn_probe_done'
        script += [
            "      if = {",
            f"        limit = {{ NOT = {{ date < {year}.{month}.{day} }} date < {year}.{month}.{day+1} }}",
            *before,
            f'        if = {{ limit = {{ {guard} }} log = "CNTEST|{label}|PASS" }}',
            f'        else = {{ log = "CNTEST|{label}|FAIL" set_country_flag = cn_probe_failed }}',
            "        " + action if action else "        set_country_flag = cn_probe_done",
            "      }",
        ]
    return "\n".join(script + ["    }", "  }", "}", ""])


def compressed_calendar(source, folder):
    """Only change dates inside a throwaway copy of the China calendar."""
    import re
    days = {1980: 9, 1982: 9, 1983: 9, 1984: 9, 1986: 10, 1987: 11, 1988: 12,
            1989: 13, 1990: 14, 1991: 15, 1992: 16, 1994: 17, 1995: 18,
            1996: 19, 1997: 21, 1998: 22, 1999: 23}

    def advance(match):
        key = match[2]
        year, month, _ = map(int, key.split("."))
        if year not in days or (year == 1980 and month < 3):
            return match[0]
        day = 20 if year == 1996 and month >= 6 else days[year]
        return match[1] + f"1980.2.{day}"

    path = Path("common/scripted_effects/CWIC_China.txt")
    data = (source / path).read_text(encoding="utf-8-sig")
    data = re.sub(r"(date [<>] )(19\d\d\.\d+\.\d+)", advance, data)
    (folder / path).parent.mkdir(parents=True, exist_ok=True)
    (folder / path).write_text(data, encoding="utf-8")
    return Path(__file__).with_name("china_decade.in").read_text(encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("year", type=int, choices=[1949, 1980])
    parser.add_argument("overlay", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--transfers", action="store_true", help="Also accelerate the two port handovers.")
    mode.add_argument("--reload", action="store_true", help="Run on the February 1980 autosave from --transfers.")
    parser.add_argument("--decade", action="store_true", help="Compress selected calendar dates after the reload checks.")
    args = parser.parse_args()
    if args.decade and not args.reload:
        parser.error("Use --decade with --reload.")
    if args.year != 1980 and (args.transfers or args.reload):
        parser.error("Transfer and reload checks require the island government in the 1980 start.")
    folder = args.overlay.resolve()
    if (folder / "common/scripted_effects/CWIC_China.txt").exists():
        parser.error("Choose a disposable overlay outside the playable mod.")
    path = folder / "common/on_actions/china_probe.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    if args.transfers:
        relative = Path("common/scripted_triggers/CWIC_China.txt")
        source = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain" / relative
        data = source.read_text(encoding="utf-8-sig")
        for date in ("1997.7.1", "1999.12.20"):
            if data.count(f"date < {date} ") != 1:
                parser.error(f"Check the actual handover guard for {date}.")
            data = data.replace(f"date < {date} ", "date < 1980.1.11 ")
        target = folder / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data, encoding="utf-8")
    if args.reload:
        data = Path(__file__).with_name("china_reload.in").read_text(encoding="utf-8")
    else:
        data = scenario(args.year, args.transfers)
    if args.decade:
        source = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
        followup = compressed_calendar(source, folder)
        data = data.rstrip()[:-1] + followup.split("{", 1)[1]
    path.write_text(data, encoding="utf-8")
    print(path)
