"""The playtest kit: decisions that put the board in any state, for a player in debug mode only.

They stand in the mod's debug_decisions category, which shows only with `is_debug = yes` (start the game with -debug).
Each one calls the board's own effects, so what a playtest sees is the board and not a copy of it. PLAYTEST.md says how
to use them; read_log.py reads what "write the board to the log" writes.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "extensions"))
from script import BLOCS, METERS, PATHS, Script, block, call, check, flag, load, no, var, when  # noqa: E402

LEVERS = ("proc", "univ", "immig", "trust", "export", "japan")
READY = "tag = USA is_ai = no is_debug = yes USA_sv_enabled_trigger = yes has_country_flag = USA_sv_initialized"
SHOWDOWNS = 13


def report_groups():
    """{line of the report: the variables it holds, without USA_sv_}. read_log.py compares the same names."""
    crises = [crisis["key"] for crisis in json.loads((HERE / "crises.json").read_text(encoding="utf-8"))["crises"]]
    return {
        "meters": METERS + ("ms_dom", "attention"),
        "levers": tuple("lv_" + key for key in LEVERS),
        "offsets": tuple("off_" + key for key in METERS),
        "share": tuple("share_" + key for key in BLOCS),
        "standing": tuple("stand_" + key for key in BLOCS),
        "added": tuple("ext_target_" + key for key in METERS),
        "crises": ("crises_open",) + tuple("crisis_" + key for key in crises),
        "paths": ("lead", "second", "ending", "era_1", "era_2", "era_3") + tuple("score_" + key for key in PATHS),
        "firms": tuple("fork_" + fork["key"] for fork in load("forks")),
        "people_1": tuple(f"person_{p['id']}_status" for p in load("people")[:10]),
        "people_2": tuple(f"person_{p['id']}_status" for p in load("people")[10:]),
        "answers": tuple(f"ans_{n}" for n in range(1, SHOWDOWNS + 1)),
    }


def report():
    # No square brackets of our own: the game reads [SVB] as a command, and what stands before a | as a category.
    lines = ['log = "SVB;begin"', when(call("cwic_started_from_1980_bookmark"), 'log = "SVB;start;1980.1.1"')]
    for group, names in report_groups().items():
        lines.append('log = "SVB;' + group + "".join(f";{name}=[?USA_sv_{name}|2]" for name in names) + '"')
    for law in load("bills"):
        for result in ("passed", "failed"):
            name = f"USA_sv_ext_law_{law['id']}_{result}"
            lines.append(when(flag(name), f'log = "SVB;flag;{name}"'))
    lines.append('log = "SVB;end"')
    return lines


def in_turn(variable, steps):
    """Do the next of the steps each time, and begin again after the last."""
    lines = ["add_to_variable = { " + variable + " = 1 }",
             when(check(variable, ">", len(steps)), var(variable, 1))]
    return lines + [when(check(variable, "=", number), *step) for number, step in enumerate(steps, 1)]


def decisions():
    crises = json.loads((HERE / "crises.json").read_text(encoding="utf-8"))["crises"]
    bills = [bill["token"] for bill in load("bills") if "law" in bill]
    voting = "has_country_flag = law_passing"

    def standing(value):
        return [var("USA_sv_stand_" + bloc, value) for bloc in BLOCS] + [call("USA_sv_bloc_states")]

    def congress(house, senate=None):
        return [var("supseat", house), senate and var("supseat_sen", senate), call("USA_refresh_congress_vote_totals")]

    open_next = [when(check("USA_sv_crisis_" + crisis["key"], "=", 0), call("USA_sv_crisis_open_" + crisis["key"]),
                      otherwise=index > 0) for index, crisis in enumerate(crises)]
    endings = [["clr_country_flag = USA_sv_closed",
                *[when("has_idea = USA_sv_ending_" + key, "remove_ideas = USA_sv_ending_" + key) for key in PATHS],
                var("USA_sv_lead", number), call("USA_sv_close"), call("USA_sv_sync")] for number in range(1, len(PATHS) + 1)]
    forks = [[var("USA_sv_fork_" + fork["key"], -1), f"country_event = {{ id = USA_SVF.{fork['id']} }}"] for fork in load("forks")]
    stories = [[var(f"USA_sv_arc_{page['id']}", -1), f"country_event = {{ id = USA_SVH.{page['id']} }}"] for page in load("arcs")]
    pages = [[f"country_event = {{ id = USA_SV.{number} }}"] for number in range(1, SHOWDOWNS + 1)]
    waiting = "OR = { " + " ".join(check("USA_sv_crisis_" + crisis["key"], "=", 0) for crisis in crises) + " }"
    running = check("USA_sv_crises_open", ">", 0)
    return [
        ("report", "write the board to the log", "Writes every number of the board to game.log. It changes nothing.", "", report()),
        ("pulse", "run one month", "Runs the monthly pulse now. The date does not move.", "", [call("USA_sv_pulse")]),
        ("attention", "fill Attention", "Sets Attention to 6.", "", [var("USA_sv_attention", 6), call("USA_sv_sync")]),
        ("allies", "every firm an ally", "Sets every Standing to 75.", "", standing(75)),
        ("enemies", "every firm hostile", "Sets every Standing to -75.", "", standing(-75)),
        ("neutral", "every firm neutral", "Sets every Standing to 0.", "", standing(0)),
        ("crisis_open", "open the next crisis", "Opens the next crisis that has not been opened, whatever the date.", waiting, open_next),
        ("crisis_pass", "weather the open crises", "Ends every open crisis as weathered.", running,
         [call("USA_sv_crisis_pass_" + crisis["key"]) for crisis in crises]),
        ("crisis_fail", "lose the open crises", "Ends every open crisis as lost.", running,
         [call("USA_sv_crisis_fail_" + crisis["key"]) for crisis in crises]),
        ("bills", "queue the two new bills", "Puts the Cooperative Research Act and the Chip Protection Act in line for the floor.", "",
         ["set_country_flag = " + token + "_vote" for token in bills]),
        ("house_pass", "enough votes to pass", "Gives the bill before Congress 300 votes in the House and 90 in the Senate.", voting, congress(300, 90)),
        ("house_fail", "too few House votes", "Leaves the bill before Congress 150 votes in the House.", voting, congress(150)),
        ("showdown", "send the next court page", "Sends the thirteen showdown pages in turn. An answer counts.", "",
         in_turn("USA_sv_dbg_showdown", pages)),
        ("fork", "send the next firm decision", "Sends the six firm decisions in turn. An answer counts.", "",
         in_turn("USA_sv_dbg_fork", forks)),
        ("story", "send the next story page", "Sends the pages about the people in turn. An answer counts.", "",
         in_turn("USA_sv_dbg_story", stories)),
        ("ending", "close the board on the next ending", "Shows the nine endings in turn. Save the game first.", "",
         in_turn("USA_sv_dbg_ending", endings)),
    ]


def generate():
    """[(path under the mod, text)]"""
    s = Script("debug")
    bodies = []
    for key, name, desc, condition, effect in decisions():
        token = "USA_sv_dbg_" + key
        s.label(token, "DEBUG Technology Base: " + name)
        s.label(token + "_desc", desc)
        bodies.append(block(token, "icon = generic_research", "allowed = { tag = USA }", "fire_only_once = no",
                            block("visible", READY, condition), "ai_will_do = { factor = 0 }",
                            block("complete_effect", block("hidden_effect", *effect))))
    header = "# Generated by _tools/silicon_valley/build_board.py (board_debug.py). Do not edit by hand.\n" \
             "# Playtest decisions. The category shows only in debug mode.\n"
    text = header + block("debug_decisions", *bodies) + "\n"
    loc = "l_english:\n" + "".join(f' {key}:0 "{value}"\n' for key, value in s.loc.items())
    return [("common/decisions/USA_Silicon_Valley_Board_debug.txt", text),
            ("localisation/english/USA_Silicon_Valley_Board_debug_l_english.yml", loc)]
