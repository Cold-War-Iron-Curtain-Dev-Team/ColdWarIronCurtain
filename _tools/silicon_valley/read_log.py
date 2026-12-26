"""Read what a playtest left in the game's logs about the American technology base.

    python -B _tools/silicon_valley/read_log.py                       the logs of this computer's last session
    python -B _tools/silicon_valley/read_log.py --logs <folder>       other logs (a folder with error.log and game.log)
    python -B _tools/silicon_valley/read_log.py --start 1980.1.1      the campaign's first day, if game.log does not say

First the lines of error.log that name the board or a file it shares. Then each report the debug decision "write the
board to the log" made, beside what script_sim.py has on that day when nobody touches the board. A report made on a
campaign's first day must agree; after a player has acted, a difference is only something to look at.
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
LOGS = HERE.parents[3] / "logs"
MINE = re.compile(r"USA_sv_|USA_SV[A-Z]?[._]|USA_Silicon_Valley|silicon_valley", re.I)
SHARED = re.compile(r"US_HOUSE\.txt|USA_congress_bill_queue|CWIC_US_Congress|Parliament\.txt|IC_localisation\.txt")
GAME_DATE = re.compile(r"\[(\d{4})\.(\d\d?)\.(\d\d?)\.\d+\]")
SMALL = 0.02        # the log is rounded to two decimals


def lines(path):
    return path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []


def errors(found):
    """({line without its time: how often}, the same for the files the board shares)"""
    mine, shared = {}, {}
    for line in found:
        text = re.sub(r"^(\[[^\]]*\])+:?\s*", "", line)
        for pattern, store in ((MINE, mine), (SHARED, shared)):
            if pattern.search(text):
                store[text] = store.get(text, 0) + 1
                break
    return mine, shared


def reports(found, start=None):
    """Each report as {"date", "start", "values", "flags", "whole"}."""
    out, now, begun = [], None, start
    for line in found:
        launch = re.search(r"Start-date: (\d+\.\d+\.\d+)", line)
        if launch and not start:
            begun = launch[1]
        if "SVB;" not in line:
            continue
        day = GAME_DATE.search(line)
        parts = line[line.index("SVB;"):].strip().split(";")[1:]
        if parts[0] == "begin":
            now = {"date": ".".join(str(int(part)) for part in day.groups()) if day else None, "start": begun,
                   "values": {}, "flags": set(), "whole": False}
            out.append(now)
        elif now is None:
            continue
        elif parts[0] == "end":
            now["whole"] = True
        elif parts[0] == "start":
            now["start"] = start or parts[1]
        elif parts[0] == "flag":
            now["flags"].add(parts[1])
        else:
            for part in parts[1:]:
                name, _, value = part.partition("=")
                try:
                    now["values"][name] = float(value.replace(",", ""))
                except ValueError:
                    now["values"][name] = value or "(empty)"
    return out


def compare(report):
    """[(name, in the game, offline)] where they differ."""
    from script_sim import Board
    board = Board(start=report["start"])
    board.advance(report["date"])
    out = []
    for name, value in report["values"].items():
        offline = board.vars.get("USA_sv_" + name, 0.0)
        if not isinstance(value, float) or abs(value - offline) > SMALL:
            out.append((name, value, offline))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--logs", type=Path, default=LOGS)
    parser.add_argument("--start")
    args = parser.parse_args()
    if not (args.logs / "error.log").exists():
        print(f"No error.log in {args.logs}")
        return 1
    mine, shared = errors(lines(args.logs / "error.log"))
    for title, store in (("Errors that name the board", mine), ("Errors in files the board shares", shared)):
        print(f"{title}: {len(store)}")
        for text, count in store.items():
            print(f"   {count}x {text[:300]}")
    found = reports(lines(args.logs / "game.log"), args.start)
    print(f"Reports in game.log: {len(found)}")
    for report in found:
        print(f"\n{report['date']} (campaign begun {report['start']})" + ("" if report["whole"] else "  INCOMPLETE"))
        if not report["date"] or not report["start"]:
            print("   no date to compare; pass --start")
            continue
        different = compare(report)
        print(f"   {len(report['values'])} numbers, {len(different)} differ from the untouched course")
        for name, value, offline in different:
            print(f"   {name:28} game {value!s:>9}   offline {offline:>9.2f}")
        for name in sorted(report["flags"]):
            print(f"   law: {name.removeprefix('USA_sv_ext_law_')}")
    return 1 if mine else 0


if __name__ == "__main__":
    sys.exit(main())
