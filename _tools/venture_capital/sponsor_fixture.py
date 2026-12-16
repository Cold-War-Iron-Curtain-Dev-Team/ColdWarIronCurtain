"""A test mod that takes the sponsor's ledger through its steps inside the game, and the check of what it logged.

  sponsor_fixture.py write <folder>      write the test mod (a fixture: not part of the mod)
  sponsor_fixture.py check <game.log>    compare the game's lines with sponsor_reference.Ledger

The test mod runs once, on the first day the ledger exists, in the scope of the sponsor:
  O  an order paid in stages: a year the treasury cannot pay, the last stage, and the research bonus it hands
     on. It runs first, while the country has no such bonus yet: the course in A hands bonuses on, and the
     country keeps them (a test mod's leavings);
  A  the course of the record, step by step, with a money scale that changes every year;
  B  a year the treasury cannot pay what a lending law and a grants law ask, and the year after;
  M  an empty ledger taken through the years of the reports: those that rest on a measure are missed;
  W  a lending law put under its last mandate, wound up, and running off;
  S  a clean ledger, left for a person to look at;
  T  the stored year put one back, so that the next day's pulse, on the game's own clock, meets a new year:
     the day after, the fixture logs what the pulse made of it. A game run waits for that line (AFTER).
It also carries a copy of the decisions with every date gate set to the start of 1949, so the decisions can be
seen and pressed in a campaign that begins in May 1949, and two decisions of its own that run the yearly
settlement for the next year in turn, or the next ten, so a person can see lending, orders and reports come
without waiting years. Nothing else differs from the mod's own files.
"""
import argparse
import re
import sys
from pathlib import Path

import build_sponsor as bs
import fixedpoint as fp
import sponsor_reference as sr

ONE = fp.SCALE
MARKER = "CWIC_SPFX;complete"
AFTER = "CWIC_SPFX;after"
DESCRIPTOR = 'name="CWIC Sponsor Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'
COURSE_CASH, FLAT = "2000", "20"
LOOK_ONE, LOOK_TEN = "CWIC_spfx_settle_next", "CWIC_spfx_settle_ten"
SCALARS = ("paid", "lent", "returned", "lost", "missed", "bonuses", "y_year", "y_lent", "y_back", "y_lost", "y_paid",
           *(f"last_{index}" for index in range(sr.LATEST)))


def scale(year):
    """A money scale for the course that changes every year and is never a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


def first(pack, kind):
    return next((m for m in sr.measures(pack) if m.kind == kind), None)


def enough(million):
    """A treasury that can pay a sum in million dollars at the flat scale, with room."""
    return f"{million / ONE * float(FLAT) / 1000 * 1.5 + 1:.3f}"


# --- The parts, as steps --------------------------------------------------------------------------------------
# ("cash", sum) ("scale", raw scale) ("enact", slot, year) ("mode", slot, mode, year) ("end", slot, year)
# ("settle", year) ("cells", slot) ("effects",) ("bonus", label, category)

def part_o(pack):
    order = first(pack, "orders")
    if not order:
        return []
    year = order.day.year
    steps = [("scale", fp.raw(FLAT)), ("cash", "1"), ("bonus", "before", order.handover), ("enact", order.slot, year),
             ("settle", year), ("cells", order.slot), ("cash", "0.0001"), ("settle", year + 1), ("cells", order.slot),
             ("cash", enough(sum(order.stages)))]
    for index in range(len(order.stages)):
        steps += [("settle", year + 2 + index), ("cells", order.slot)]
    return [*steps, ("effects",), ("bonus", "after", order.handover)]


def part_a(pack):
    steps = [("cash", COURSE_CASH)]
    for step in sr.course_steps(pack):
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        steps += [("scale", scale(year)), step]
    return [*steps, ("effects",), *(("cells", m.slot) for m in sr.measures(pack))]


def part_b(pack):
    steps = [("scale", fp.raw(FLAT)), ("cash", "1")]
    for measure in (first(pack, "lending"), first(pack, "grants")):
        if measure:
            year = measure.flows[0][0]
            steps += [("enact", measure.slot, measure.day.year), ("cash", "0.0001"), ("settle", year), ("cells", measure.slot), ("effects",),
                      ("cash", enough(2 * max(amount for _, amount in measure.flows))), ("settle", year + 1), ("cells", measure.slot), ("effects",)]
    return steps


def part_m(pack):
    years = sorted({r.year for r in sr.reports(pack)})
    return [("scale", fp.raw(FLAT)), ("cash", "1"), *(("settle", year) for year in years)]


def part_w(pack):
    law = first(pack, "lending")
    if not law:
        return []
    year = law.flows[0][0]
    steps = [("scale", fp.raw(FLAT)), ("cash", enough(8 * max(amount for _, amount in law.flows))), ("enact", law.slot, law.day.year)]
    steps += [("settle", year + index) for index in range(3)]
    if len(law.modes) > 1:
        steps += [("mode", law.slot, len(law.modes) - 1, year + 3), ("settle", year + 3)]
    steps += [("end", law.slot, year + 4), *(("settle", year + 4 + index) for index in range(4)), ("cells", law.slot), ("effects",)]
    return steps


PARTS = (("O", part_o), ("A", part_a), ("B", part_b), ("M", part_m), ("W", part_w))


# --- The steps as script --------------------------------------------------------------------------------------

def call(effect, **temps):
    return [f"set_temp_variable = {{ cwic_sp_{name} = {value} }}" for name, value in temps.items()] + [f"{effect} = yes"]


def shown(names, digits=5):
    lines = [f"set_variable = {{ global.cwic_spfx_{index} = {name} }}" for index, name in enumerate(names)]
    return lines, ";".join(f"[?global.cwic_spfx_{index}|{digits}]" for index in range(len(names)))


def script(steps):
    lines = []
    for step in steps:
        kind = step[0]
        if kind == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
        elif kind == "scale":
            lines.append(f"set_variable = {{ global.cwic_sp_k = {bs.num(step[1])} }}")
        elif kind == "enact":
            lines += call("cwic_sp_enact", slot=step[1], enact_year=step[2])
        elif kind == "mode":
            lines += call("cwic_sp_set_mode", slot=step[1], new_mode=step[2], mode_year=step[3])
        elif kind == "end":
            lines += call("cwic_sp_end", slot=step[1], end_year=step[2])
        elif kind == "settle":
            lines += call("cwic_sp_settle_year", year=step[1])
        elif kind == "cells":
            copies, text = shown([f"cwic_sp_{name}^{step[1]}" for name in bs.ARRAYS])
            lines += [*copies, f'log = "CWIC_SPFX;cells;{step[1]};{text}"']
        elif kind == "effects":
            copies, text = shown([f"cwic_sp_mod_{token}" for token in sr.MODIFIERS] + [f"cwic_sp_{name}" for name in SCALARS])
            lines += [*copies, f'log = "CWIC_SPFX;effects;{text}"',
                      f'if = {{ limit = {{ has_dynamic_modifier = {{ modifier = {bs.MODIFIER} }} }} log = "CWIC_SPFX;modifier;1" }}',
                      'else = { log = "CWIC_SPFX;modifier;0" }']
        else:
            lines += [f'if = {{ limit = {{ has_tech_bonus = {{ category = {step[2]} }} }} log = "CWIC_SPFX;bonus;{step[1]};1" }}',
                      f'else = {{ log = "CWIC_SPFX;bonus;{step[1]};0" }}']
    return lines


def render(pack):
    effects = [
        "# Generated by _tools/venture_capital/sponsor_fixture.py. A test fixture: not part of the mod.",
        "",
        "# An empty ledger and no carry.",
        "cwic_spfx_reset = {",
        *(f"\tclear_array = cwic_sp_{name}" for name in (*bs.ARRAYS, "seen")),
        *(f"\tset_variable = {{ cwic_sp_{name} = 0 }}" for name in SCALARS),
        "\tset_variable = { cwic_vc_carry = 0 }",
        "\tcwic_sp_sync = yes",
        "}",
        "",
        "cwic_spfx_run = {",
        "\tset_variable = { global.cwic_spfx_money = currentMoney }",
        "\tset_variable = { global.cwic_spfx_carry = cwic_vc_carry }",
        "\tset_variable = { global.cwic_spfx_k = global.cwic_sp_k }",
        '\tlog = "CWIC_SPFX;seat;[?global.cwic_spfx_k|5];[?global.cwic_stock_k|5];[?global.cwic_spfx_money|5];[?global.year|0];[?global.cwic_spfx_carry|5]"',
        "",
    ]
    for name, part in PARTS:
        steps = part(pack)
        if steps:
            effects += [f'\tlog = "CWIC_SPFX;begin;{name}"', "\tcwic_spfx_reset = yes", *("\t" + line for line in script(steps)),
                        f'\tlog = "CWIC_SPFX;end;{name}"', ""]
    effects += [
        "\t# S. A clean ledger, the treasury and the scale as they were.",
        "\tcwic_spfx_reset = yes",
        "\tset_variable = { currentMoney = global.cwic_spfx_money }",
        "\tset_variable = { cwic_vc_carry = global.cwic_spfx_carry }",
        "\tset_variable = { global.cwic_sp_k = global.cwic_spfx_k }",
        "",
        "\t# T. The stored year put one back: tomorrow's pulse meets a new year and must settle.",
        "\tset_variable = { global.cwic_sp_year = global.year }",
        "\tsubtract_from_variable = { global.cwic_sp_year = 1 }",
        "\tset_variable = { global.cwic_spfx_day = global.cwic_stock_day }",
        f'\tlog = "{MARKER}"',
        "}",
        "",
        "# The day after: what the pulse made of the new year.",
        "cwic_spfx_after = {",
        f'\tlog = "{AFTER};[?global.cwic_sp_year|0];[?global.year|0]"',
        "}",
        "",
        "# The yearly settlement for the next year in turn, starting with the year of the campaign's own.",
        "cwic_spfx_next = {",
        "\tif = {",
        "\t\tlimit = { NOT = { check_variable = { global.cwic_spfx_look > 0 } } }",
        "\t\tset_variable = { global.cwic_spfx_look = global.year }",
        "\t}",
        "\tset_temp_variable = { cwic_sp_year = global.cwic_spfx_look }",
        "\tcwic_sp_settle_year = yes",
        "\tadd_to_variable = { global.cwic_spfx_look = 1 }",
        "}",
        "",
    ]
    tag = sr.tag(pack)
    actions = "\n".join([
        "# Generated by _tools/venture_capital/sponsor_fixture.py. A test fixture: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {tag}",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_spfx_done }",
        f"\t\t\t\t\thas_country_flag = {bs.FLAG}",
        "\t\t\t\t\tcheck_variable = { global.cwic_sp_k > 0 }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_spfx_done",
        "\t\t\t\tcwic_spfx_run = yes",
        "\t\t\t}",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {tag}",
        "\t\t\t\t\thas_global_flag = cwic_spfx_done",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_spfx_after }",
        "\t\t\t\t\tNOT = { check_variable = { global.cwic_spfx_day = global.cwic_stock_day } }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_spfx_after",
        "\t\t\t\tcwic_spfx_after = yes",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    look = ["# Generated by _tools/venture_capital/sponsor_fixture.py. A test fixture: not part of the mod.",
            "# Two more decisions on the ledger: the yearly settlement for the next year in turn, and for the next ten.",
            f"{bs.CATEGORY} = {{"]
    for name, times in ((LOOK_ONE, 1), (LOOK_TEN, 10)):
        look += [f"\t{name} = {{",
                 "\t\ticon = generic_research",
                 f"\t\tallowed = {{ original_tag = {tag} }}",
                 "\t\tvisible = { has_global_flag = cwic_spfx_done }",
                 "\t\tai_will_do = { factor = 0 }",
                 "\t\tcomplete_effect = {",
                 f"\t\t\tcustom_effect_tooltip = {name}_tt",
                 "\t\t\thidden_effect = {",
                 *(["\t\t\t\tcwic_spfx_next = yes"] * times),
                 "\t\t\t}",
                 "\t\t}",
                 "\t}"]
    look += ["}", ""]
    words = "\n".join([
        "l_english:",
        f' {LOOK_ONE}:0 "TEST MOD: settle the next year"',
        f' {LOOK_ONE}_desc:0 "Not part of the mod. Runs the yearly settlement of the ledger for the next year in turn."',
        f' {LOOK_ONE}_tt:0 "The ledger is settled for one more year."',
        f' {LOOK_TEN}:0 "TEST MOD: settle the next ten years"',
        f' {LOOK_TEN}_desc:0 "Not part of the mod. Runs the yearly settlement of the ledger ten times, a year after a year."',
        f' {LOOK_TEN}_tt:0 "The ledger is settled for ten more years."',
        "",
    ])
    return {
        "descriptor.mod": DESCRIPTOR,
        "common/scripted_effects/zz_cwic_sponsor_fixture_effects.txt": "\n".join(effects),
        "common/on_actions/zz_cwic_sponsor_fixture_on_actions.txt": actions,
        # The same file name as the mod's, so this copy takes its place: every date gate at the start of 1949.
        "common/decisions/" + bs.DECISIONS.name: bs.build_decisions(pack, lift_dates=True),
        "common/decisions/zz_cwic_sponsor_fixture_decisions.txt": "\n".join(look),
        "localisation/english/zz_cwic_sponsor_fixture_l_english.yml": words,
    }


# --- What the reference makes of the same steps -----------------------------------------------------------------

def ledger_line(kind, year, slot, twin):
    values = (twin.in_force() * ONE, twin.out_total(), twin.paid, twin.lent, twin.returned, twin.lost, twin.carry, twin.money)
    return ["CWIC_SPONSOR", kind, str(year), str(slot), *(fp.show(value, 0 if index == 0 else 5) for index, value in enumerate(values))]


def settled(twin, year, k):
    """The lines of one yearly pass, in the order the script logs them: deliveries, reports, then the ledger."""
    bonuses, seen = len(twin.bonuses), list(twin.seen)
    twin.settle(year, k)
    lines = [["CWIC_SPONSOR", "deliver", str(year + 1), str(slot)] for what, slot, _ in twin.bonuses[bonuses:] if what == "order"]
    for slot, (before, after) in enumerate(zip(seen, twin.seen)):
        if before != after and after in (sr.SEEN_FILED * ONE, sr.SEEN_MISSED * ONE):
            lines.append(["CWIC_SPONSOR", "report", str(year), str(slot), "1" if after == sr.SEEN_FILED * ONE else "0"])
    return [*lines, ledger_line("settle", year, -1, twin)]


def expect(pack, steps, twin=None):
    """(twin, lines) for a part's steps."""
    twin = twin or sr.Ledger(pack, 0)
    k, lines = fp.raw(FLAT), []
    for step in steps:
        kind = step[0]
        if kind == "cash":
            twin.money = fp.raw(step[1])
        elif kind == "scale":
            k = step[1]
        elif kind == "enact":
            if twin.enact(step[1], step[2]):
                lines.append(ledger_line("enact", step[2], step[1], twin))
        elif kind == "mode":
            if twin.set_mode(step[1], step[2]):
                lines.append(["CWIC_SPONSOR", "mode", str(step[3]), str(step[1]), str(step[2])])
        elif kind == "end":
            if twin.end(step[1]):
                lines.append(ledger_line("end", step[2], step[1], twin))
        elif kind == "settle":
            lines += settled(twin, step[1], k)
        elif kind == "cells":
            lines.append(["CWIC_SPFX", "cells", str(step[1]), *(fp.show(getattr(twin, name)[step[1]], 5) for name in bs.ARRAYS)])
        elif kind == "effects":
            scalars = {"bonuses": len(twin.bonuses) * ONE, **{f"last_{index}": value for index, value in enumerate(twin.last)}}
            values = [*twin.effects().values(), *(scalars[name] if name in scalars else getattr(twin, name) for name in SCALARS)]
            lines += [["CWIC_SPFX", "effects", *(fp.show(value, 5) for value in values)],
                      ["CWIC_SPFX", "modifier", "1" if twin.in_force() else "0"]]
        else:
            lines.append(["CWIC_SPFX", "bonus", step[1], "1" if any(category == step[2] for _, _, category in twin.bonuses) else "0"])
    return twin, lines


# --- Reading the log ---------------------------------------------------------------------------------------------

def read_log(path):
    parts, current = {"": []}, ""
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"(CWIC_(?:SPFX|SPONSOR);.*)$", line)
        if not match:
            continue
        fields = match[1].strip().split(";")
        if fields[:2] == ["CWIC_SPFX", "begin"]:
            current = fields[2]
            parts[current] = []
        elif fields[:2] == ["CWIC_SPFX", "end"]:
            current = ""
        else:
            parts[current].append(fields)
    return parts


class Report:
    def __init__(self):
        self.rows = []

    def add(self, name, passed, detail=""):
        self.rows.append((name, bool(passed), detail))

    def show(self):
        for name, passed, detail in self.rows:
            print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))
        failed = sum(1 for _, passed, _ in self.rows if not passed)
        print(f"{len(self.rows) - failed} of {len(self.rows)} checks passed.")
        return not failed


def same_line(logged, expected):
    """Words equal, numbers equal as counts: the game may print fewer trailing digits than the reference."""
    if len(logged) != len(expected) or logged[:2] != expected[:2]:
        return False
    if expected[1] == "bonus":
        return logged == expected
    return all(fp.raw(a) == fp.raw(b) for a, b in zip(logged[2:], expected[2:]))


def same_lines(logged, wanted):
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same_line(a, b)]
    detail = f"{len(logged)} lines, {len(wanted)} wanted"
    if wrong:
        detail += f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}"
    return len(logged) == len(wanted) and not wrong, detail


TITLES = {
    "O": "O: an order is paid in stages, loses a year the treasury cannot pay, and hands its bonus on with the last",
    "A": "A: the course of the record, every figure as the reference has it",
    "B": "B: a year the treasury cannot pay, nothing is lent or granted and the measure gives nothing; the next year it does",
    "M": "M: with no measure in force, every report that rests on one is missed",
    "W": "W: a lending law under another mandate, wound up, is repaid and written off and lends no more",
}


def check(path):
    pack = sr.load()
    parts = read_log(path)
    report = Report()
    outside = parts.get("", [])
    seat = next((fields for fields in outside if fields[:2] == ["CWIC_SPFX", "seat"]), None)
    report.add("the ledger was seated and its scale read from the market's", seat is not None and fp.raw(seat[2]) > 0 and fp.raw(seat[2]) == fp.raw(seat[3]),
               f"scale {seat[2]}, treasury {seat[4]}, year {seat[5]}" if seat else "no line")
    report.add("the fixture ran to its end", any(fields[:2] == ["CWIC_SPFX", "complete"] for fields in outside))
    for name, part in PARTS:
        steps = part(pack)
        if not steps:
            continue
        twin, wanted = expect(pack, steps)
        passed, detail = same_lines(parts.get(name, []), wanted)
        report.add(TITLES[name], passed, detail)
        if name == "O":
            bonus = [fields[2:] for fields in wanted if fields[1] == "bonus"]
            report.add("O: the reference has the bonus after the delivery and not before", bonus == [["before", "0"], ["after", "1"]], f"{bonus}")
        elif name == "A":
            filed = sum(1 for seen in twin.seen if seen == sr.SEEN_FILED * ONE)
            report.add("A: on the record's course every report is filed", filed == len(twin.reports), f"{filed} of {len(twin.reports)}")
        elif name == "B":
            unpaid = [fp.raw(fields[5]) // ONE for fields in wanted if fields[1] == "cells"]
            report.add("B: the reference has each law unpaid, then paid", unpaid and unpaid == [1, 0] * (len(unpaid) // 2), f"{unpaid}")

    # T. Between the fixture's last line and the line of the day after, the game's own pulse has settled once.
    # The treasury and the carry are the campaign's own by then and may have moved overnight: they are not compared.
    done = next((index for index, fields in enumerate(outside) if fields[:2] == ["CWIC_SPFX", "complete"]), None)
    later = next((index for index, fields in enumerate(outside) if fields[:2] == ["CWIC_SPFX", "after"]), None)
    after = outside[later] if later is not None else None
    between = outside[done + 1:later] if None not in (done, later) else []
    turn = [fields for fields in between if fields[:2] == ["CWIC_SPONSOR", "settle"]]
    wanted = None
    if seat is not None:
        year = int(seat[5])
        twin = sr.Ledger(pack, fp.raw(seat[4]), carry=fp.raw(seat[6]))
        wanted = settled(twin, year - 1, fp.raw(seat[2]))
    report.add("T: the day after, the game's own daily pulse met a new year and settled the year before, once",
               wanted is not None and len(turn) == 1 and len(between) == len(wanted)
               and all(same_line(a[:-2], b[:-2]) if b[1] == "settle" else same_line(a, b) for a, b in zip(between, wanted)),
               f"{len(turn)} settlement(s)" + (f": {';'.join(turn[0])}" if turn else "") + ("" if after else "; no line of the day after"))
    report.add("T: the pulse then holds the new year", None not in (after, seat) and after[2] == after[3] == seat[5],
               ";".join(after[2:]) if after else "no line")
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    args = parser.parse_args()
    if args.action == "write":
        pack = sr.load()
        assert not sr.problems(pack)
        for name, text in render(pack).items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            # A text file is read by the game only with the byte-order mark.
            target.write_bytes(text.encode("utf-8-sig" if name.endswith(".yml") else "utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not check(args.path):
        sys.exit(1)


if __name__ == "__main__":
    raise SystemExit(main())
