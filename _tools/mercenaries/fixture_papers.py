"""Write the run-only mod for reading the papers in the game.

    python -B _tools/mercenaries/fixture_papers.py [--tag=USA] [--date=1976.3.3] [--start=1949]

(Write the options with an equals sign: fixture.py, which this borrows its paths from, reads any
bare word on the command line as a folder.)

Not part of the mod. It depends on the isolated copy of CWIC (see fixture.py). A game can only be
started in 1949 or 1980, and a paper is written for its country and its date, so the run mod:
  - carries copies of the mercenary scripts in which every test of the date is answered as on the
    day given by --date (offices, firms on the hire list, the name of a country's own company);
  - makes the three periods a matter of a variable, so one run can show the paper of each period;
  - adds hidden events cwic_run.N. Each sets up what one paper needs and opens it. They are fired
    from the console ("event cwic_run.12"), so nothing depends on where a button is on the screen.
    A paper that needs nothing set up is opened by its own number ("event cwic_merc.3");
  - on the first day gives the country played political power and money, and has Mexico and
    Canada post one tender each;
  - lists the four mercenary decision categories first;
  - with --start=1980 empties the 1949 bookmark, so that -start_tag begins in 1980.
The console command "tag FRA" changes the country played, so one game can show several families:
fire cwic_run.10 (money) and found a company (cwic_merc.22) again for each.
The date line of a paper shows the real date of the run (the game's own day, month and year), not
the day given by --date. Enable mod/CWIC_Merc_Base.mod and mod/CWIC_Merc_Papers.mod;
system.log must say "Active Mod Count: 2". The run prints the list of its events.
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
ERAS = "abc"


def report(by, firm, job, result, paid, cost, wounded, kit, squad, where, named):
    """One closed contract written into the record, as the two effects of the mod write it."""
    rows = dict(job=job, result=result, paid=paid, cost=cost, loss=0, country=where, wia=wounded, kit=kit, leak=0,
                s=squad, by=by, firm=firm, prov=0, first="cm_first^0" if named else 0,
                last="cm_last^0" if named else 0, origin="cm_origin_id^0" if named else 0)
    return "\n".join([f"add_to_array = {{ cm_log_{name} = {value} }}" for name, value in rows.items()] + [
        "set_variable = { cm_report = cm_log_job^num }", "set_variable = { cm_log = cm_log_job^num }",
        "subtract_from_variable = { cm_log = 1 }", "country_event = { id = cwic_merc.1 }"])


def case(n, stage, job, paper):
    """A paper of one of the four cases: the case, the contracts completed, the work asked for."""
    return "\n".join([f"set_variable = {{ cm_doc_case = {n} }}", f"set_variable = {{ cm_campaign_stage = {stage} }}",
                      f"set_variable = {{ cm_job = {job} }}", "set_variable = { cm_term = 120 }",
                      "set_variable = { cm_quote = 14 }", f"country_event = {{ id = cwic_merc.{paper} }}"])


# The work asked for at each stage of a case (CWIC_Mercenaries_management.txt, cwic_merc_campaigns).
# Katanga (case 2) is told by scenes and has no papers.
CASE_JOBS = {1: (3, 6, 5), 3: (10, 5, 4), 4: (1, 1, 1)}
CASE_PAPER = {1: 13, 3: 15, 4: 16}

# A company two classes up, with money, works, tours served and a damaged lot: what the papers of the
# company's own business (30 to 35) and the decisions of the compound and the stores have to show.
GROWN = "\n".join([
    "set_variable = { cm_funds = 90 }", "set_variable = { cm_level = 3 }", "set_variable = { cm_rep = 45 }",
    "set_variable = { cm_building^1 = 3 }", "set_variable = { cm_building^4 = 1 }", "set_variable = { cm_building^8 = 1 }",
    *[f"set_variable = {{ cm_duty^{i} = {tours} }}" for i, tours in enumerate((2, 1, 3, 1))],
    "add_to_variable = { cm_gear^2 = 1 }", "set_variable = { cm_damage^2 = 1 }",
    "cwic_merc_capacity = yes", "cwic_merc_recalculate = yes", "cwic_merc_d_bars = yes"])
# The company's own ledger in one line of game.log, to compare before and after a decision.
OWN = ('log = "' + TAG + '|own|[THIS.GetTag]|funds=[?cm_funds|1]|staff=[?cm_staff|0]|squads=[?cm_srole^num|0]|'
       'command=[?cm_building^1|0]|pool=[?cm_building^8|0]|lane0=[?cm_queue^0|0]|left0=[?cm_left^0|0]|'
       'arms=[?cm_gear^1|0]|kits=[?cm_gear^2|0]|kits_damaged=[?cm_damage^2|0]|project=[?cm_project|0]|'
       'work=[?cm_work|0]|form=[?cm_charter|0]|director=[?cm_director|0]|base=[?cm_base|0]|'
       'rank0=[?cm_rank^0|0]|rank2=[?cm_rank^2|0]|page=[?cm_reg_page|0]"')

# Number, what it does, the effect. All are hidden events fired from the console.
EVENTS = [
    (10, "money, political power, the ledger, two tenders", PREPARE + "\ncwic_merc_setup = yes"),
    (11, "values for the papers opened by their own number",
     "set_variable = { cm_payroll = 3.4 }\ncwic_merc_d_spokesman = yes\nset_variable = { cm_leak_client = MEX.id }\n"
     "set_variable = { cm_project = 1 }"),
    (12, "paper 20, the order (training)",
     "set_variable = { cm_phase = 0 }\nset_variable = { cm_pick = 1 }\ncwic_merc_d_order = yes"),
    (13, "paper 21, the strength of a formation",
     "set_variable = { cm_phase = 0 }\nset_variable = { cm_pick = 11 }\ncwic_merc_d_order = yes"),
    (14, "paper 23, the staff plan (Mexico's tender)",
     "set_variable = { cm_want = MEX.id }\ncwic_merc_d_propose = yes\n"
     "if = {\n\tlimit = { has_variable = cm_employer }\n\tcountry_event = { id = cwic_merc.23 }\n}"),
    (15, "paper 24, an invitation from Mexico", "MEX = { country_event = { id = cwic_run.16 } }"),
    (16, "(Mexico's side of 15)",
     "every_country = {\n\tlimit = { is_ai = no }\n\tcountry_event = { id = cwic_merc.24 }\n}"),
    (17, "paper 1, final account (own company)", report(0, 0, 3, 1, 8, 3, 2, 1, 1, "MEX.id", True)),
    (18, "paper 1, final account (a firm, failed)", report(1, 2, 8, 3, 4, 0, 0, 0, 0, "THIS.id", False)),
    (20, "paper 22, the founding paper (through the charter decision's effect, which names the director)",
     "cwic_merc_d_charter = yes"),
    (19, "paper 7, thirty days to run (a firm's formation)",
     "set_variable = { cm_vendor = 2 }\nset_variable = { cm_grade = 3 }\nset_variable = { cm_term = 180 }\n"
     "set_variable = { cm_quote = 24 }\ncountry_event = { id = cwic_merc.7 }"),
    (30, "a company grown for its own business (class 3, $90M, works, tours served, a damaged lot)", GROWN),
    (31, "paper 30, the recruiting board", "cwic_merc_d_board = yes"),
    (32, "paper 31, the promotion board", "cwic_merc_d_ask_promotions = yes"),
    (33, "paper 32, the survey of sites", "cwic_merc_d_ask_move = yes"),
    (34, "paper 33, the change of form", "cwic_merc_d_ask_reform = yes"),
    (35, "paper 34, a new director", "cwic_merc_d_ask_director = yes"),
    (36, "paper 35, the squads (infantry)", "set_variable = { cm_pick = 1 }\ncwic_merc_d_squad_plan = yes"),
    (37, "paper 9, a trial passed: the design board's three courses",
     "set_variable = { cm_project = 6 }\nset_variable = { cm_result = 1 }\ncountry_event = { id = cwic_merc.9 }"),
    (38, "the company's own ledger to game.log", OWN),
    *[(40 + i, f"period {letter}", f"set_variable = {{ global.run_era = {i} }}") for i, letter in enumerate(ERAS, 1)],
    *[(100 + 10 * n + stage, f"paper 11, case {n}, {stage} contracts done", case(n, stage, CASE_JOBS[n][stage], 11))
      for n in CASE_JOBS for stage in (0, 1, 2)],
    (125, "paper 11, case 2 at war, 1 contract done", case(2, 1, 11, 11)),
    *[(150 + n, f"paper 12, case {n} closed", case(n, 3, CASE_JOBS[n][2], 12)) for n in CASE_JOBS],
    *[(160 + 10 * n + stage, f"paper {CASE_PAPER[n]}, case {n}, {stage} contracts done",
       case(n, stage, CASE_JOBS[n][stage - 1], CASE_PAPER[n])) for n in CASE_JOBS for stage in (1, 2, 3)],
]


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
    # The period of the day given, unless the run has asked for another (cwic_run.41 to 43).
    own = "a" if today < 19600101 else "b" if today < 19800101 else "c"
    periods = {letter: f"check_variable = {{ global.run_era = {i} }}" for i, letter in enumerate(ERAS, 1)}
    periods[own] = " ".join(f"NOT = {{ check_variable = {{ global.run_era = {i} }} }}"
                            for i, letter in enumerate(ERAS, 1) if letter != own)
    text, eras = re.subn(r"cwic_merc_era_(\w) = \{[^}]*\}",
                         lambda found: f"cwic_merc_era_{found.group(1)} = {{ {periods[found.group(1)]} }}", text)
    return text, count + eras


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="USA", help="the country played in the run")
    parser.add_argument("--date", default="1976.3.3", help="the day the scripts are to believe it is")
    parser.add_argument("--start", default="1949", choices=("1949", "1980"), help="the bookmark the game starts in")
    args = parser.parse_args()
    first = "\n".join(["set_global_flag = run_ready", PREPARE, f'log = "{TAG}|ready|[THIS.GetTag]|[GetDateText]"'])
    actions = ("# Generated by _tools/mercenaries/fixture_papers.py. A test fixture: not part of the mod.\n"
               "on_actions = {\n\ton_daily = {\n\t\teffect = {\n\t\t\tif = {\n\t\t\t\tlimit = { tag = " + args.tag +
               " NOT = { has_global_flag = run_ready } }\n" + indent(first, 4) + "\n\t\t\t}\n\t\t}\n\t}\n}\n")
    events = "add_namespace = cwic_run\n" + "".join(
        f"# {what}\ncountry_event = {{\n\tid = cwic_run.{n}\n\thidden = yes\n\tis_triggered_only = yes\n"
        f"\timmediate = {{\n{indent(effect, 2)}\n\t\tlog = \"{TAG}|run|{n}|[THIS.GetTag]\"\n\t}}\n}}\n"
        for n, what, effect in EVENTS)
    # The four mercenary categories are listed first, so that the decisions need no scrolling to find.
    categories = (MOD / "common/decisions/categories/CWIC_Mercenaries.txt").read_text(encoding="utf-8-sig")
    raised, count = re.subn(r"priority = (\d+)", lambda m: "priority = " + str(9900 + int(m.group(1))), categories)
    assert count == 4, count
    files = {
        "common/decisions/categories/CWIC_Mercenaries.txt": raised,
        "common/on_actions/zz_cwic_merc_papers_on_actions.txt": actions,
        "events/zz_cwic_merc_papers.txt": events,
        "descriptor.mod": f'name="CWIC Mercenary Papers Run"\nversion="1"\ndependencies={{\n\t"{COPY_NAME}"\n}}\n',
    }
    if args.start == "1980":
        # -start_tag takes the default bookmark: with the 1949 one emptied, 1980 is the only one.
        files["common/bookmarks/the_gathering_storm.txt"] = "bookmarks = { }\n"
    # The mercenary scripts that look at the date, answered for the day given.
    today = number(args.date)
    for path in sorted((MOD / "common").rglob("*Mercenaries*.txt")):
        text, count = frozen(path.read_text(encoding="utf-8-sig"), today)
        if count:
            files[path.relative_to(MOD).as_posix()] = text
            print("date tests answered:", count, "in", path.relative_to(MOD).as_posix())
    # Nothing of an earlier run may stay (its decisions, its bookmark).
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
    (PROFILE / "mod" / "CWIC_Merc_Papers.mod").write_bytes(
        (files["descriptor.mod"] + 'path="' + TARGET.as_posix() + '"\n').encode("utf-8"))
    print("run mod written to", TARGET, "for", args.tag, "as on", args.date, "from the", args.start, "start")
    for n, what, _effect in EVENTS:
        print(f"  event cwic_run.{n:<4} {what}")
