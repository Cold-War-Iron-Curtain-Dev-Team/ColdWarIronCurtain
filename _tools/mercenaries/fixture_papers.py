"""Write the run-only mod for reading the papers in the game.

    python -B _tools/mercenaries/fixture_papers.py [--tag=USA] [--date=1976.3.3]

(Write the options with an equals sign: fixture.py, which this borrows its paths from, reads any
bare word on the command line as a folder.)

Not part of the mod. It depends on the isolated copy of CWIC (see fixture.py). A game can only be
started in 1949 or 1980, and a paper is written for its country and its date, so the run mod:
  - carries copies of the mercenary scripts in which every test of the date is answered as on the
    day given by --date (offices, firms on the hire list, the name of a country's own company);
  - makes the three periods a matter of a flag, so one run can show the paper of each period;
  - adds a decision category "RUN: papers", listed first. Each of its decisions sets up what one
    paper needs and opens it. They can be pressed in order, top to bottom;
  - on the first day gives the country played political power and money, and has Mexico and
    Canada post one tender each.
Nothing here says whether the game's own date prints as a paper would write it: [GetDateText]
shows the real date of the run. Enable mod/CWIC_Merc_Base.mod and mod/CWIC_Merc_Papers.mod;
system.log must say "Active Mod Count: 2".
"""
import argparse
import re

from fixture import COPY, COPY_NAME, MOD, PROFILE

TARGET = COPY.parent / "merc-papers"
TAG = "CWIC_PAPERS"

TENDER = """{who} = {{
	if = {{
		limit = {{ NOT = {{ check_variable = {{ cm_phase = 1 }} }} }}
		cwic_merc_setup = yes
		set_variable = {{ cm_job = {job} }}
		set_variable = {{ cm_grade = 1 }}
		set_variable = {{ cm_discretion = 1 }}
		cwic_merc_quote = yes
		cwic_merc_offer_contract = yes
	}}
}}"""
PREPARE = "\n".join([
    "add_political_power = 300",
    "if = {\n\tlimit = { check_variable = { currentMoney < 1 } }\n\tset_variable = { currentMoney = 1 }\n}",
    TENDER.format(who="MEX", job=9),
    TENDER.format(who="CAN", job=3),
])


def era(letter):
    return "\n".join(("set_global_flag" if other == letter else "clr_global_flag") + " = run_era_" + other
                     for other in "abc")


def report(by, firm, job, result, paid, cost, wounded, kit, squad, where, named):
    """One closed contract written into the record, as the two effects of the mod write it."""
    rows = dict(job=job, result=result, paid=paid, cost=cost, loss=0, country=where, wia=wounded, kit=kit, leak=0,
                s=squad, by=by, firm=firm, prov=0, first="cm_first^0" if named else 0,
                last="cm_last^0" if named else 0, origin="cm_origin_id^0" if named else 0)
    return "\n".join([f"add_to_array = {{ cm_log_{name} = {value} }}" for name, value in rows.items()] + [
        "set_variable = { cm_report = cm_log_job^num }", "set_variable = { cm_log = cm_log_job^num }",
        "subtract_from_variable = { cm_log = 1 }", "country_event = { id = cwic_merc.1 }"])


# Key, what the list shows, what pressing it does. Read top to bottom.
PAPERS = [
    ("run_00_prepare", "RUN 00 money, political power, two tenders", PREPARE),
    ("run_01_values", "RUN 01 how dates and names print", "set_variable = { cm_leak_client = MEX.id }\ncountry_event = { id = cwic_run.1 }"),
    ("run_02_founding", "RUN 02 paper 22 founding", era("b") + "\ncwic_merc_d_charter = yes"),
    ("run_03_order", "RUN 03 paper 20 the order (training)", era("b") + "\nset_variable = { cm_pick = 1 }\ncwic_merc_d_order = yes"),
    ("run_04_plan", "RUN 04 paper 23 staff plan (Mexico)",
     era("b") + "\nset_variable = { cm_want = MEX.id }\ncwic_merc_d_propose = yes\n"
     "if = {\n\tlimit = { has_variable = cm_employer }\n\tcountry_event = { id = cwic_merc.23 }\n}"),
    *[(f"run_0{5 + i}_pay_{letter}", f"RUN 0{5 + i} paper 2 payroll, period {letter}",
       era(letter) + "\nset_variable = { cm_payroll = 3.4 }\ncwic_merc_d_spokesman = yes\ncountry_event = { id = cwic_merc.2 }")
      for i, letter in enumerate("bac")],
    ("run_08_press", "RUN 08 paper 10 press abroad", era("b") + "\nset_variable = { cm_leak_client = MEX.id }\ncountry_event = { id = cwic_merc.10 }"),
    ("run_09_press_home", "RUN 09 paper 26 press at home", era("b") + "\nset_variable = { cm_leak_client = THIS.id }\ncountry_event = { id = cwic_merc.26 }"),
    ("run_10_account", "RUN 10 paper 1 final account (own company)",
     era("b") + "\n" + report(0, 0, 3, 1, 8, 3, 2, 1, 1, "MEX.id", True)),
    ("run_11_account_firm", "RUN 11 paper 1 final account (a firm, failed)",
     era("b") + "\n" + report(1, 2, 8, 3, 4, 0, 0, 0, 0, "THIS.id", False)),
]
VALUES = "\\n".join([
    "GetDateText: [GetDateText]", "GetYear, GetMonth: [GetYear], [GetMonth]",
    "Root capital city: [Root.Capital.GetCapitalVictoryPointName]", "Root capital state: [Root.Capital.GetName]",
    "Client by variable, city: [?cm_leak_client.Capital.GetCapitalVictoryPointName]",
    "Client by variable, names: [?cm_leak_client.GetName] / [?cm_leak_client.GetNameDef] / [?cm_leak_client.GetAdjective]",
    "MEX capital city: [MEX.Capital.GetCapitalVictoryPointName]",
    "Site: [?cm_site.GetName]. Base: [?cm_base.GetName]",
    "Company: [CM_company]. Director: [CM_director]. Spokesman: [CM_doc_person]",
    "Minister: [CM_uk_minister_cap]. Office: [CM_uk_fo]. Reference: [CM_uk_ref]",
    "Firm 2: [CM_firm_2]. Firm 10: [CM_firm_10]. Precedent: [CM_precedent]. Rival: [CM_rival]",
])


def indent(text, depth):
    return "\n".join("\t" * depth + line if line else line for line in text.splitlines())


def number(date):
    y, m, d = map(int, date.split("."))
    return y * 10000 + m * 100 + d


def frozen(text, today):
    """The script with every test of the date answered as on the day given."""
    def answer(found):
        sign, day = found.group(1), number(found.group(2))
        return "always = " + ("yes" if (today < day if sign == "<" else today > day) else "no")
    text, count = re.subn(r"date ([<>]) (\d+\.\d+\.\d+)", answer, text)
    periods = {"a": "has_global_flag = run_era_a", "c": "has_global_flag = run_era_c",
               "b": "NOT = { has_global_flag = run_era_a } NOT = { has_global_flag = run_era_c }"}
    text, eras = re.subn(r"cwic_merc_era_(\w) = \{[^}]*\}",
                         lambda found: f"cwic_merc_era_{found.group(1)} = {{ {periods[found.group(1)]} }}", text)
    return text, count + eras


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="USA", help="the country played in the run")
    parser.add_argument("--date", default="1976.3.3", help="the day the scripts are to believe it is")
    args = parser.parse_args()
    first = "\n".join(["set_global_flag = run_ready", PREPARE, f'log = "{TAG}|ready|[THIS.GetTag]|[GetDateText]"'])
    actions = ("# Generated by _tools/mercenaries/fixture_papers.py. A test fixture: not part of the mod.\n"
               "on_actions = {\n\ton_daily = {\n\t\teffect = {\n\t\t\tif = {\n\t\t\t\tlimit = { tag = " + args.tag +
               " NOT = { has_global_flag = run_ready } }\n" + indent(first, 4) + "\n\t\t\t}\n\t\t}\n\t}\n}\n")
    categories = (MOD / "common/decisions/categories/CWIC_Mercenaries.txt").read_text(encoding="utf-8-sig")
    raised, count = re.subn(r"priority = (\d+)", lambda m: "priority = " + str(9900 + int(m.group(1))), categories)
    assert count == 2, count
    raised += "\nCM_run = {\n\ticon = generic_research\n\tpriority = 99999\n\tallowed = { always = yes }\n\tvisible = { is_ai = no }\n}\n"
    decisions = "CM_run = {\n" + "\n".join(
        indent(f"{key} = {{\n\ticon = generic_research\n\tfire_only_once = no\n\tvisible = {{ is_ai = no }}\n"
               f"\tcomplete_effect = {{\n{indent(effect, 2)}\n\t}}\n\tai_will_do = {{ factor = 0 }}\n}}", 1)
        for key, _title, effect in PAPERS) + "\n}\n"
    event = ("add_namespace = cwic_run\ncountry_event = {\n\tid = cwic_run.1\n\ttitle = cwic_run.1.t\n\tdesc = cwic_run.1.d\n"
             "\tis_triggered_only = yes\n\toption = { name = cwic_run.1.a }\n}\n")
    strings = "l_english:\n" + "".join(f' {key}:0 "{title}"\n' for key, title, _effect in PAPERS) + \
        ' CM_run:0 "RUN: papers"\n cwic_run.1.t:0 "Run: values"\n cwic_run.1.a:0 "Close."\n' + f' cwic_run.1.d:0 "{VALUES}"\n'
    files = {
        "common/on_actions/zz_cwic_merc_papers_on_actions.txt": actions,
        "common/decisions/categories/CWIC_Mercenaries.txt": raised,
        "common/decisions/zz_cwic_merc_papers.txt": decisions,
        "events/zz_cwic_merc_papers.txt": event,
        "descriptor.mod": f'name="CWIC Mercenary Papers Run"\nversion="1"\ndependencies={{\n\t"{COPY_NAME}"\n}}\n',
    }
    # The mercenary scripts that look at the date, answered for the day given.
    today = number(args.date)
    for path in sorted((MOD / "common").rglob("*Mercenaries*.txt")):
        text, count = frozen(path.read_text(encoding="utf-8-sig"), today)
        if count:
            files[path.relative_to(MOD).as_posix()] = text
            print("date tests answered:", count, "in", path.relative_to(MOD).as_posix())
    for rel, text in files.items():
        path = TARGET / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    path = TARGET / "localisation/english/zz_cwic_merc_papers_l_english.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(strings.encode("utf-8-sig"))
    lines = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig").splitlines()
    lines = [line for line in lines if not line.strip().startswith(("path", "name"))]
    base = "\n".join([f'name="{COPY_NAME}"'] + lines + [f'path="{COPY.as_posix()}"']) + "\n"
    (PROFILE / "mod" / "CWIC_Merc_Base.mod").write_bytes(base.encode("utf-8"))
    (PROFILE / "mod" / "CWIC_Merc_Papers.mod").write_bytes(
        (files["descriptor.mod"] + 'path="' + TARGET.as_posix() + '"\n').encode("utf-8"))
    print("run mod written to", TARGET, "for", args.tag, "as on", args.date)
