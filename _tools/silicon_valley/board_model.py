"""Play the American technology base offline, from the mod's own script.

    python -B _tools/silicon_valley/board_model.py            courses and what each lands or loses
    python -B _tools/silicon_valley/board_model.py --bars     each card's bar beside its site's Momentum
    python -B _tools/silicon_valley/board_model.py --tiers    the starting values of a late bookmark beside
                                                              what the record's course reaches on that day

The script is run by script_sim.py, so there is no second copy of the formulas to keep in step. A course is a
set of lever settings held from the first day and a set of showdown answers; every other answer is the record's.
"""
import json
import sys
from pathlib import Path

from script_sim import MOD, Board, as_date, every, first, next_day, parse_file

HERE = Path(__file__).resolve().parent
CARDS = json.loads((HERE / "breakthroughs.json").read_text(encoding="utf-8"))["cards"]
LOST_OFFSET = 100
BLOCS = [bloc["key"] for bloc in json.loads((HERE / "blocs.json").read_text(encoding="utf-8"))["blocs"]]
_PROGRAMS = json.loads((HERE / "programs.json").read_text(encoding="utf-8"))["programs"]
PROGRAMS = [program["key"] for program in _PROGRAMS if not program.get("alternative")]      # on the record
ALTERNATIVES = [program["key"] for program in _PROGRAMS if program.get("alternative")]      # refused on the record
START_1949 = "1949.5.23"   # common/bookmarks/the_gathering_storm.txt
START_1980 = "1980.1.1"    # common/bookmarks/1980.txt
END = "2005.1.1"
METERS = ("talent", "capital", "demand", "openness", "bell", "valley", "ms", "ms_dom")
OFFSETS = ("off_talent", "off_capital", "off_demand", "off_openness", "off_bell", "off_valley", "off_ms")
SITE_FLAG = {"bell": None, "valley": "USA_sv_valley_open", "ms": "USA_sv_ms_open"}


CRISES = {crisis["key"]: crisis["name"] for crisis in json.loads((HERE / "crises.json").read_text(encoding="utf-8"))["crises"]}


def crises_lost(board):
    """The names of the crises a course lost."""
    return [name for key, name in CRISES.items() if board.vars.get(f"USA_sv_crisis_{key}") == 3]


ENDINGS = [path["name"] for path in json.loads((HERE / "paths.json").read_text(encoding="utf-8"))["paths"]]


def ending(board):
    """The name of the ending a course closed on, or None if the board is still open."""
    number = int(board.vars.get("USA_sv_ending", 0))
    return ENDINGS[number - 1] if number else None


def keep_up(board, keys=PROGRAMS):
    """A player who starts every program as soon as it is open and Washington has the Attention."""
    for key in keys:
        board.click(f"sv_prog_{key}_start")


def course(levers=None, answers=None, start=START_1949, until=END, hook=None, programs=True, player=None, alternatives=False):
    """Run one course. Levers are held by a player; without any the country is an AI's.

    A player starts every program of the record when he can (keep_up) unless `programs` is False, and those
    refused on the record too if `alternatives` is True.
    """
    human = bool(levers) if player is None else player
    board = Board(start=start, ai=not human, answers={f"USA_SV.{page}": letter for page, letter in (answers or {}).items()})
    for lever, setting in (levers or {}).items():
        board.vars[f"USA_sv_lv_{lever}"] = float(setting)

    def monthly(state):
        if human and programs:
            keep_up(state)
        if human and alternatives:
            keep_up(state, ALTERNATIVES)
        if hook:
            hook(state)
    board.monthly_hook = monthly
    return board.advance(until)


def cards(board):
    """Card id -> 'landed', 'late' (landed after a failed try), 'lost', 'had' (before the start) or None."""
    result = {}
    sent = {event for _, event, _ in board.log}
    for card in CARDS:
        cid = card["id"]
        if f"USA_SVB.{cid}" in sent:
            result[cid] = "late" if board.vars.get(f"USA_sv_bt_{cid}_slips", 0) > 0 else "landed"
        elif f"USA_SVB.{cid + LOST_OFFSET}" in sent:
            result[cid] = "lost"
        elif board.has_flag(board.flags, f"USA_sv_bt_{cid}"):
            result[cid] = "had"
        else:
            result[cid] = None
    return result


def snapshot(board):
    return {name: board.vars.get(f"USA_sv_{name}", 0.0) for name in METERS + OFFSETS + ("bell_status",)}


def init_tiers():
    """The late-bookmark blocks of USA_sv_init: [(date, {variable: value})]."""
    effects = parse_file(MOD / "common/scripted_effects/USA_Silicon_Valley_Board_effects.txt")
    body = first(first(effects, "USA_sv_init"), "if")
    tiers = []
    for block in every(body, "if"):
        date = first(first(block, "limit", []), "date")
        if date:
            values = {name[7:]: float(value) for entry in every(block, "set_variable") for name, _, value in entry}
            tiers.append((date, values))
    return tiers


def record_at(dates):
    """The record's course from 1949 on the day after each date: what a campaign started then should hold.
    Returns {date: (snapshot, flags set)}."""
    board = Board(start=START_1949)
    result = {}
    for date in sorted(dates, key=as_date):
        board.advance(".".join(str(part) for part in next_day(as_date(date))))
        result[date] = (snapshot(board), {flag for flag in board.flags if board.has_flag(board.flags, flag)})
    return result


def bars():
    def run(levers):
        seen = {}

        def hook(board):
            for card in CARDS:
                flag = SITE_FLAG[card["site"]]
                if card["id"] not in seen and board.date > as_date(card["date"]) and (not flag or board.has_flag(board.flags, flag)):
                    seen[card["id"]] = board.vars.get(f"USA_sv_{card['site']}", 0.0)

        course(levers, hook=hook)
        return seen

    record, low = run(None), run(dict(proc=0, univ=0, immig=0))
    print("card                              site    bar  record  all-low")
    for card in CARDS:
        print(f"{card['name'][:32]:33} {card['site']:6} {card['bar']:4} {record[card['id']]:7.0f} {low[card['id']]:8.0f}")


def tiers():
    listed = init_tiers()
    reached = record_at([date for date, _ in listed])
    for date, values in listed:
        state, _ = reached[date]
        print(f"date > {date}")
        for name in METERS + ("bell_status",):
            script = values.get(name)
            mark = "" if script is None or abs(script - state[name]) <= 2 else "   <-- differs"
            print(f"   {name:12} script {'' if script is None else format(script, '.0f'):>4}   record's course {state[name]:6.1f}{mark}")


COURSES = (
    ("the record's course", {}, {}),
    ("procurement, grants and immigration low", dict(proc=0, univ=0, immig=0), {}),
    ("procurement, grants and immigration high", dict(proc=2, univ=2, immig=2), {}),
    ("procurement low only", dict(proc=0), {}),
    ("research grants low only", dict(univ=0), {}),
    ("aggressive antitrust", dict(trust=2), {}),
    ("lenient antitrust", dict(trust=0), {}),
    ("strict export controls", dict(export=2), {}),
    ("divestiture in 1956", {}, {2: "b"}),
    ("suit dropped in 1956 and case dropped in 1982", {}, {2: "c", 7: "c"}),
    ("Microsoft divided in 2001", {}, {12: "b"}),
)


def report(name, board):
    result = cards(board)
    names = {card["id"]: card["name"] for card in CARDS}
    live = [cid for cid, state in result.items() if state != "had"]
    landed = [cid for cid in live if result[cid] in ("landed", "late")]
    late = [names[cid] for cid in live if result[cid] == "late"]
    lost = [names[cid] for cid in live if result[cid] == "lost"]
    print(f"{name}: landed {len(landed)}/{len(live)}" + (f"; late: {', '.join(late)}" if late else "") + (f"; lost: {', '.join(lost)}" if lost else "")
          + (f"; crises lost: {', '.join(crises_lost(board))}" if crises_lost(board) else "")
          + (f"; ending: {ending(board)}" if ending(board) else ""))


def main():
    if "--bars" in sys.argv[1:]:
        return bars()
    if "--tiers" in sys.argv[1:]:
        return tiers()
    print("the record's course by year:")

    def watch(board):
        if board.date[1] == 1 and board.date[0] in (1950, 1960, 1970, 1975, 1980, 1985, 1990, 1995, 2000, 2004):
            s = snapshot(board)
            print(f"   {board.date[0]}: talent {s['talent']:.0f} capital {s['capital']:.0f} demand {s['demand']:.0f} openness {s['openness']:.0f}"
                  f" | bell {s['bell']:.0f} valley {s['valley']:.0f} microsoft {s['ms']:.0f} hold {s['ms_dom']:.0f}")
            print("         share " + "  ".join(f"{key} {board.vars.get('USA_sv_share_' + key, 0):.0f}" for key in BLOCS)
                  + "   standing " + "  ".join(f"{key} {board.vars.get('USA_sv_stand_' + key, 0):+.0f}" for key in BLOCS))

    course(hook=watch)
    for name, levers, answers in COURSES:
        report(name, course(levers, answers))
    report("a player who keeps the levers and starts every program", course(player=True))
    report("a player who starts no program", course(player=True, programs=False))
    report("the record's course from the 1980 bookmark", course(start=START_1980))


if __name__ == "__main__":
    main()
