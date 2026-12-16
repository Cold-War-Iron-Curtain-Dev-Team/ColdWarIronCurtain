"""A test mod that takes the covert book through its steps inside the game, and the check of what it logged.

  covert_fixture.py write <folder>      write the test mod (a fixture: not part of the mod)
  covert_fixture.py check <game.log>    compare the game's lines with covert_reference.Book

The test mod runs once, on the first day the book exists, in the scope of the United States:
  P  a programme paid for in stages: a year the treasury cannot pay, the last stage, the research bonus it
     hands on, and its end. It runs first, while the country has no such bonus yet: the course in A hands on
     every programme's bonus, and the country keeps them (a test mod's leavings);
  A  the course of the record, step by step, with a money scale that changes every year;
  B  a subsidy the treasury cannot pay, and a holding it cannot open;
  C  the decision's own test of the treasury, at sums around the edge;
  S  a clean book with the President's leave, left for a person to look at;
  T  the stored year put one back, so that the next day's pulse, on the game's own clock, meets a new year:
     the day after, the fixture logs what the pulse made of it. A game run waits for that line (AFTER).
It also carries a copy of the decisions with every date gate set to the start of 1949, so the decisions can be
seen and pressed in a campaign that begins in May 1949, and one decision of its own among the programmes that
runs the yearly settlement for the next year in turn, so a person can see a programme through its stages
without waiting years. Nothing else differs from the mod's own files.
"""
import argparse
import re
import sys
from pathlib import Path

import build_covert as bc
import covert_reference as cr
import fixedpoint as fp

ONE = fp.SCALE
PLAYER = "USA"
MARKER = "CWIC_CBFX;complete"
AFTER = "CWIC_CBFX;after"
TURN_METER = "10"                                                # a meter for the pulse of the day after to decay
DESCRIPTOR = 'name="CWIC Covert Book Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'
COURSE_CASH, SMALL_CASH = "1000", "10"
FIELDS = ("held", "retained", "paid", "returned", "exposure", "carry", "money")
EDGE = ("0.078", "0.079", "0.08", "0.081", "0.082", "0.083")      # around the 80 thousandths the insurance complex costs at 20
STAGED, STAGED_OPEN = "u2", 1954                                 # the programme part P takes through its stages
LOOK = "CWIC_cbfx_settle_next"                                   # the test mod's own decision


def scale(year):
    """A money scale for the course that changes every year and is never a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


def call(effect, **temps):
    return [f"set_temp_variable = {{ cwic_cb_{name} = {value} }}" for name, value in temps.items()] + [f"{effect} = yes"]


def settle(year, ban=False):
    flag = "set_global_flag" if ban else "clr_global_flag"
    return [f"{flag} = cwic_vc_church_committee_ban", *call("cwic_cb_settle_year", year=year)]


def set_scale(k):
    return [f"set_variable = {{ global.cwic_cb_k = {bc.num(k)} }}"]


def unpaid_log(label, slots):
    lines = [f"set_variable = {{ global.cwic_cbfx_{index} = cwic_cb_unpaid^{slot} }}" for index, slot in enumerate(slots)]
    lines.append("set_variable = { global.cwic_cbfx_9 = cwic_cb_mod_propaganda_mission_factor }")
    shown = ";".join(f"[?global.cwic_cbfx_{index}|0]" for index in range(len(slots)))
    lines.append(f'log = "CWIC_CBFX;{label};{shown};[?global.cwic_cbfx_9|5]"')
    return lines


def part_a(book):
    lines = ['log = "CWIC_CBFX;begin;A"', "cwic_cbfx_reset = yes", f"set_variable = {{ currentMoney = {COURSE_CASH} }}"]
    for step in cr.course_steps(book):
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        lines += set_scale(scale(year))
        if step[0] == "settle":
            lines += settle(step[1], ban=step[2])
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=step[1], open_year=step[2])
        elif step[0] == "close":
            lines += call("cwic_cb_end", slot=step[1], close_year=step[2])
        elif step[0] == "leave":
            lines.append(f"add_to_variable = {{ cwic_vc_covert_exposure = {cr.LEAVE_ADDS} }}")
        else:
            lines.append(f"subtract_from_variable = {{ cwic_vc_covert_exposure = {cr.PRESS_TAKES} }}")
    for index, token in enumerate(cr.MODIFIERS):
        lines.append(f"set_variable = {{ global.cwic_cbfx_{index} = cwic_cb_mod_{token} }}")
    shown = ";".join(f"[?global.cwic_cbfx_{index}|5]" for index in range(len(cr.MODIFIERS)))
    lines += [f'log = "CWIC_CBFX;effects;{shown}"',
              "if = { limit = { has_dynamic_modifier = { modifier = cwic_cb_book } } log = \"CWIC_CBFX;modifier;1\" }",
              "else = { log = \"CWIC_CBFX;modifier;0\" }",
              'log = "CWIC_CBFX;end;A"']
    return lines


def part_b(book):
    slot = {h.key: h.slot for h in cr.holdings(book)}
    radio, congress, insurance = slot["free_europe"], slot["congress"], slot["insurance"]
    lines = ['log = "CWIC_CBFX;begin;B"', "cwic_cbfx_reset = yes", f"set_variable = {{ currentMoney = {SMALL_CASH} }}", *set_scale(fp.raw("20")),
             *call("cwic_cb_open", slot=radio, open_year=1949), *call("cwic_cb_open", slot=congress, open_year=1950)]
    for cash, year in (("0.005", 1951), ("0.05", 1952), ("5", 1953)):
        lines += [f"set_variable = {{ currentMoney = {cash} }}", *settle(year), *unpaid_log("unpaid", (radio, congress))]
    lines += ["set_variable = { currentMoney = 0 }", *call("cwic_cb_open", slot=insurance, open_year=1962),
              f"set_variable = {{ global.cwic_cbfx_0 = cwic_cb_state^{insurance} }}", 'log = "CWIC_CBFX;refused;[?global.cwic_cbfx_0|0]"',
              'log = "CWIC_CBFX;end;B"']
    return lines


def stage_log(slot, token):
    names = (f"cwic_cb_built^{slot}", f"cwic_cb_served^{slot}", f"cwic_cb_unpaid^{slot}", f"cwic_cb_mod_{token}",
             "cwic_cb_serving", "cwic_cb_building", "cwic_cb_paid_tech")
    lines = [f"set_variable = {{ global.cwic_cbfx_{index} = {name} }}" for index, name in enumerate(names)]
    shown = ";".join(f"[?global.cwic_cbfx_{index}|5]" for index in range(len(names)))
    return [*lines, f'log = "CWIC_CBFX;stage;{shown}"']


def bonus_log(label, category):
    return [f'if = {{ limit = {{ has_tech_bonus = {{ category = {category} }} }} log = "CWIC_CBFX;bonus;{label};1" }}',
            f'else = {{ log = "CWIC_CBFX;bonus;{label};0" }}']


def programme_steps(book):
    """Part P as steps: ("open" | "end" | "settle", year), ("cash", sum), ("stage",), ("bonus", label)."""
    yield ("cash", SMALL_CASH)
    yield ("bonus", "before")
    yield ("open", STAGED_OPEN)
    yield ("settle", STAGED_OPEN)            # the year of the contract: no stage
    yield ("stage",)
    yield ("cash", "0.0001")
    yield ("settle", STAGED_OPEN + 1)        # a stage the treasury cannot pay: a year lost
    yield ("stage",)
    yield ("cash", "5")
    year = STAGED_OPEN + 2
    for _ in next(h for h in cr.holdings(book) if h.key == STAGED).stages:
        yield ("settle", year)
        yield ("stage",)
        year += 1
    yield ("bonus", "after")
    yield ("end", year)
    yield ("stage",)


def part_p(book):
    holding = next(h for h in cr.holdings(book) if h.key == STAGED)
    token = next(iter(holding.effects))
    lines = ['log = "CWIC_CBFX;begin;P"', "cwic_cbfx_reset = yes", *set_scale(fp.raw("20"))]
    for step in programme_steps(book):
        if step[0] == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
        elif step[0] == "bonus":
            lines += bonus_log(step[1], holding.handover)
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=holding.slot, open_year=step[1])
        elif step[0] == "end":
            lines += call("cwic_cb_end", slot=holding.slot, close_year=step[1])
        elif step[0] == "settle":
            lines += settle(step[1])
        else:
            lines += stage_log(holding.slot, token)
    lines.append('log = "CWIC_CBFX;end;P"')
    return lines


def part_c(book):
    insurance = next(h for h in cr.holdings(book) if h.key == "insurance")
    lines = ['log = "CWIC_CBFX;begin;C"', "cwic_cbfx_reset = yes", *set_scale(fp.raw("20"))]
    for cash in EDGE:
        lines += [f"set_variable = {{ currentMoney = {cash} }}", f"set_temp_variable = {{ cwic_cb_due = {bc.num(insurance.open_usd)} }}",
                  f"if = {{ limit = {{ cwic_cb_can_pay = yes }} log = \"CWIC_CBFX;can;{cash};1\" }}",
                  f"else = {{ log = \"CWIC_CBFX;can;{cash};0\" }}"]
    lines.append('log = "CWIC_CBFX;end;C"')
    return lines


def render(book):
    effects = [
        "# Generated by _tools/venture_capital/covert_fixture.py. A test fixture: not part of the mod.",
        "",
        "# An empty book, no carry, a still meter, no ban.",
        "cwic_cbfx_reset = {",
        "\tclear_array = cwic_cb_state",
        "\tclear_array = cwic_cb_since",
        "\tclear_array = cwic_cb_unpaid",
        "\tclear_array = cwic_cb_built",
        "\tclear_array = cwic_cb_served",
        "\tset_variable = { cwic_cb_retained = 0 }",
        "\tset_variable = { cwic_cb_paid = 0 }",
        "\tset_variable = { cwic_cb_paid_tech = 0 }",
        "\tset_variable = { cwic_cb_returned = 0 }",
        "\tset_variable = { cwic_vc_carry = 0 }",
        "\tset_variable = { cwic_vc_covert_exposure = 0 }",
        "\tclr_global_flag = cwic_vc_church_committee_ban",
        "\tcwic_cb_sync = yes",
        "}",
        "",
        "cwic_cbfx_run = {",
        "\tset_variable = { global.cwic_cbfx_money = currentMoney }",
        "\tset_variable = { global.cwic_cbfx_carry = cwic_vc_carry }",
        "\tset_variable = { global.cwic_cbfx_meter = cwic_vc_covert_exposure }",
        "\tset_variable = { global.cwic_cbfx_k = global.cwic_cb_k }",
        "\tset_variable = { global.cwic_cbfx_0 = 0 }",
        "\tif = { limit = { has_country_flag = cwic_vc_has_positions } set_variable = { global.cwic_cbfx_0 = 1 } }",
        "\tset_variable = { global.cwic_cbfx_1 = 0 }",
        "\tif = { limit = { has_global_flag = cwic_vc_church_committee_ban } set_variable = { global.cwic_cbfx_1 = 1 } }",
        '\tlog = "CWIC_CBFX;seat;[?global.cwic_cbfx_k|5];[?global.cwic_stock_k|5];[?global.cwic_cbfx_money|5];[?global.cwic_cbfx_0|0];[?global.cwic_cbfx_1|0];[?global.year|0];[?global.cwic_cbfx_carry|5]"',
        "",
        *("\t" + line for part in (part_p(book), part_a(book), part_b(book), part_c(book)) for line in [*part, ""]),
        "\t# S. A clean book with the President's leave, the treasury and the scale as they were.",
        "\tcwic_cbfx_reset = yes",
        "\tset_variable = { currentMoney = global.cwic_cbfx_money }",
        "\tset_variable = { cwic_vc_carry = global.cwic_cbfx_carry }",
        "\tset_variable = { cwic_vc_covert_exposure = global.cwic_cbfx_meter }",
        "\tset_variable = { global.cwic_cb_k = global.cwic_cbfx_k }",
        "\tset_country_flag = cwic_vc_covert_channel_authorized",
        "",
        "\t# T. A meter to decay and the stored year put one back: tomorrow's pulse meets a new year and must settle.",
        f"\tset_variable = {{ cwic_vc_covert_exposure = {TURN_METER} }}",
        "\tset_variable = { global.cwic_cb_year = global.year }",
        "\tsubtract_from_variable = { global.cwic_cb_year = 1 }",
        "\tset_variable = { global.cwic_cbfx_day = global.cwic_stock_day }",
        f'\tlog = "{MARKER}"',
        "}",
        "",
        "# The day after: what the pulse made of the new year, then the meter as it was.",
        "cwic_cbfx_after = {",
        "\tset_variable = { global.cwic_cbfx_0 = cwic_vc_covert_exposure }",
        f'\tlog = "{AFTER};[?global.cwic_cb_year|0];[?global.year|0];[?global.cwic_cbfx_0|5]"',
        "\tset_variable = { cwic_vc_covert_exposure = global.cwic_cbfx_meter }",
        "}",
        "",
    ]
    actions = "\n".join([
        "# Generated by _tools/venture_capital/covert_fixture.py. A test fixture: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {PLAYER}",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_cbfx_done }",
        "\t\t\t\t\thas_country_flag = cwic_cb_has_book",
        "\t\t\t\t\tcheck_variable = { global.cwic_cb_k > 0 }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_cbfx_done",
        "\t\t\t\tcwic_cbfx_run = yes",
        "\t\t\t}",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {PLAYER}",
        "\t\t\t\t\thas_global_flag = cwic_cbfx_done",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_cbfx_after }",
        "\t\t\t\t\tNOT = { check_variable = { global.cwic_cbfx_day = global.cwic_stock_day } }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_cbfx_after",
        "\t\t\t\tcwic_cbfx_after = yes",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    look = "\n".join([
        "# Generated by _tools/venture_capital/covert_fixture.py. A test fixture: not part of the mod.",
        "# One more decision among the programmes: the yearly settlement for the next year in turn, starting with",
        "# the year after the campaign's own, so that a programme signed today is paid its first stage at once.",
        f"{bc.TECH_CATEGORY} = {{",
        f"\t{LOOK} = {{",
        "\t\ticon = generic_research",
        f"\t\tallowed = {{ original_tag = {PLAYER} }}",
        "\t\tvisible = { has_global_flag = cwic_cbfx_done }",
        "\t\tai_will_do = { factor = 0 }",
        "\t\tcomplete_effect = {",
        f"\t\t\tcustom_effect_tooltip = {LOOK}_tt",
        "\t\t\thidden_effect = {",
        "\t\t\t\tif = {",
        "\t\t\t\t\tlimit = { NOT = { check_variable = { global.cwic_cbfx_look > 0 } } }",
        "\t\t\t\t\tset_variable = { global.cwic_cbfx_look = global.year }",
        "\t\t\t\t\tadd_to_variable = { global.cwic_cbfx_look = 1 }",
        "\t\t\t\t}",
        "\t\t\t\tset_temp_variable = { cwic_cb_year = global.cwic_cbfx_look }",
        "\t\t\t\tcwic_cb_settle_year = yes",
        "\t\t\t\tadd_to_variable = { global.cwic_cbfx_look = 1 }",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    words = "\n".join([
        "l_english:",
        f' {LOOK}:0 "TEST MOD: settle the next year"',
        f' {LOOK}_desc:0 "Not part of the mod. Runs the yearly settlement of the book for the next year in turn, so that a programme can be seen through its stages without waiting."',
        f' {LOOK}_tt:0 "The book is settled for one more year."',
        "",
    ])
    return {
        "descriptor.mod": DESCRIPTOR,
        "common/scripted_effects/zz_cwic_covert_fixture_effects.txt": "\n".join(effects),
        "common/on_actions/zz_cwic_covert_fixture_on_actions.txt": actions,
        # The same file name as the mod's, so this copy takes its place: every date gate at the start of 1949.
        "common/decisions/" + bc.DECISIONS.name: bc.build_decisions(book, lift_dates=True),
        "common/decisions/zz_cwic_covert_fixture_decisions.txt": look,
        "localisation/english/zz_cwic_covert_fixture_l_english.yml": words,
    }


# --- Reading the log ---------------------------------------------------------------------------------------------

def read_log(path):
    parts, current = {"": []}, ""
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"(CWIC_(?:CBFX|COVERT);.*)$", line)
        if not match:
            continue
        fields = match[1].strip().split(";")
        if fields[:2] == ["CWIC_CBFX", "begin"]:
            current = fields[2]
            parts[current] = []
        elif fields[:2] == ["CWIC_CBFX", "end"]:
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


def book_line(kind, year, slot, twin):
    values = (twin.held() * ONE, twin.retained, twin.paid, twin.returned, twin.exposure, twin.carry, twin.money)
    return ["CWIC_COVERT", kind, str(year), str(slot), *(fp.show(value, 0 if index == 0 else 5) for index, value in enumerate(values))]


def deliver_line(year, slot):
    return ["CWIC_COVERT", "deliver", str(year), str(slot)]


def same_line(logged, expected):
    """Words equal, numbers equal as counts: the game may print fewer trailing digits than the reference."""
    if len(logged) != len(expected) or logged[:2] != expected[:2]:
        return False
    return all(fp.raw(a) == fp.raw(b) for a, b in zip(logged[2:], expected[2:]))


def expected_course(book):
    twin = cr.Book(book, fp.raw(COURSE_CASH))
    lines = []
    for step in cr.course_steps(book):
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        k = scale(year)
        if step[0] == "settle":
            before = len(twin.delivered)
            twin.settle(step[1], k, ban=step[2])
            lines += [deliver_line(step[1] + 1, slot) for slot, _ in twin.delivered[before:]]
            lines.append(book_line("settle", step[1], -1, twin))
        elif step[0] == "open":
            twin.open(step[1], step[2], k)
            lines.append(book_line("open", step[2], step[1], twin))
        elif step[0] == "close":
            twin.close(step[1], step[2], k)
            lines.append(book_line("end", step[2], step[1], twin))
        elif step[0] == "leave":
            twin.exposure += fp.raw(cr.LEAVE_ADDS)
        else:
            twin.exposure -= fp.raw(cr.PRESS_TAKES)
    return twin, lines


def expected_unpaid(book):
    slot = {h.key: h.slot for h in cr.holdings(book)}
    radio, congress = slot["free_europe"], slot["congress"]
    k = fp.raw("20")
    twin = cr.Book(book, fp.raw(SMALL_CASH))
    lines = [None, None]
    twin.open(radio, 1949, k)
    lines[0] = book_line("open", 1949, radio, twin)
    twin.open(congress, 1950, k)
    lines[1] = book_line("open", 1950, congress, twin)
    for cash, year in (("0.005", 1951), ("0.05", 1952), ("5", 1953)):
        twin.money = fp.raw(cash)
        twin.settle(year, k)
        lines.append(book_line("settle", year, -1, twin))
        lines.append(["CWIC_CBFX", "unpaid", fp.show(twin.unpaid[radio], 0), fp.show(twin.unpaid[congress], 0),
                      fp.show(twin.effects()["propaganda_mission_factor"], 5)])
    twin.money = 0
    opened = twin.open(slot["insurance"], 1962, k)
    lines.append(["CWIC_CBFX", "refused", "1" if opened else "0"])
    return lines


def expected_programme(book):
    holding = next(h for h in cr.holdings(book) if h.key == STAGED)
    token = next(iter(holding.effects))
    slot, k = holding.slot, fp.raw("20")
    twin = cr.Book(book, 0)
    lines = []
    for step in programme_steps(book):
        if step[0] == "cash":
            twin.money = fp.raw(step[1])
        elif step[0] == "bonus":
            lines.append(["CWIC_CBFX", "bonus", step[1], "1" if twin.delivered else "0"])
        elif step[0] == "open":
            twin.open(slot, step[1], k)
            lines.append(book_line("open", step[1], slot, twin))
        elif step[0] == "end":
            twin.close(slot, step[1], k)
            lines.append(book_line("end", step[1], slot, twin))
        elif step[0] == "settle":
            before = len(twin.delivered)
            twin.settle(step[1], k)
            lines += [deliver_line(step[1] + 1, done) for done, _ in twin.delivered[before:]]
            lines.append(book_line("settle", step[1], -1, twin))
        else:
            values = (twin.built[slot], twin.served[slot], twin.unpaid[slot], twin.effects()[token],
                      twin.serving() * ONE, twin.building() * ONE, twin.paid_tech)
            lines.append(["CWIC_CBFX", "stage", *(fp.show(value, 5) for value in values)])
    return twin, lines


def same_lines(logged, wanted):
    """(equal, detail) for two lists of log lines; a line of words alone is compared as words."""
    def same(a, b):
        return a == b if b[1] == "bonus" else same_line(a, b)
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same(a, b)]
    detail = f"{len(logged)} lines" + (f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}" if wrong else "")
    return len(logged) == len(wanted) and not wrong, detail


def check(path):
    book = cr.load()
    parts = read_log(path)
    report = Report()
    outside = parts.get("", [])
    seat = next((fields for fields in outside if fields[:2] == ["CWIC_CBFX", "seat"]), None)
    report.add("the book was seated and its scale read from the market's", seat is not None and fp.raw(seat[2]) > 0 and fp.raw(seat[2]) == fp.raw(seat[3]),
               f"scale {seat[2]}, treasury {seat[4]}, year {seat[7]}" if seat else "no line")
    report.add("the country had no venture stakes and no ban at the start, as the reference assumes", seat is not None and seat[5:7] == ["0", "0"])
    report.add("the fixture ran to its end", any(fields[:2] == ["CWIC_CBFX", "complete"] for fields in outside))

    twin, wanted = expected_course(book)
    logged = [fields for fields in parts.get("A", []) if fields[0] == "CWIC_COVERT"]
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same_line(a, b)]
    report.add(f"A: the course of the record, {len(wanted)} steps, every figure as the reference has it",
               len(logged) == len(wanted) and not wrong,
               f"{len(logged)} lines" + (f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}" if wrong else ""))
    effects = next((fields for fields in parts.get("A", []) if fields[:2] == ["CWIC_CBFX", "effects"]), None)
    report.add("A: the effects left at the end are those of the holdings still held and paid",
               effects is not None and [fp.raw(text) for text in effects[2:]] == list(twin.effects().values()))
    modifier = next((fields for fields in parts.get("A", []) if fields[:2] == ["CWIC_CBFX", "modifier"]), None)
    report.add("A: the modifier is on the country exactly while something is held",
               modifier is not None and modifier[2] == ("1" if twin.held() else "0"))

    wanted = expected_unpaid(book)
    logged = parts.get("B", [])
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same_line(a, b)]
    report.add("B: an unpaid subsidy stops the effect until it is paid, and an empty treasury opens nothing",
               len(logged) == len(wanted) and not wrong,
               f"{len(logged)} lines" + (f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}" if wrong else ""))

    insurance = next(h for h in cr.holdings(book) if h.key == "insurance")
    wanted = []
    for cash in EDGE:
        twin = cr.Book(book, fp.raw(cash))
        wanted.append(["CWIC_CBFX", "can", cash, "1" if twin.can_pay(insurance.open_usd, fp.raw("20")) else "0"])
    logged = parts.get("C", [])
    report.add("C: the decision's test of the treasury answers as the reference at every sum around the edge",
               logged == wanted, " ".join(fields[3] for fields in logged) + " / " + " ".join(fields[3] for fields in wanted))
    report.add("C: the edge is met from both sides", {fields[3] for fields in wanted} == {"0", "1"})

    twin, wanted = expected_programme(book)
    passed, detail = same_lines(parts.get("P", []), wanted)
    report.add("P: a programme is paid for in stages, loses a year the treasury cannot pay, and serves with the last",
               passed, detail)
    bonus = {fields[2]: fields[3] for fields in parts.get("P", []) if fields[:2] == ["CWIC_CBFX", "bonus"]}
    report.add("P: the country holds the research bonus after the delivery and not before",
               bonus == {"before": "0", "after": "1"} and len(twin.delivered) == 1, f"{bonus}")

    # T. Between the fixture's last line and the line of the day after, the game's own pulse has settled once.
    # The treasury and the carry are the campaign's own by then and may have moved overnight: they are not compared.
    done = next((index for index, fields in enumerate(outside) if fields[:2] == ["CWIC_CBFX", "complete"]), None)
    later = next((index for index, fields in enumerate(outside) if fields[:2] == ["CWIC_CBFX", "after"]), None)
    after = outside[later] if later is not None else None
    turn = [fields for fields in outside[done + 1:later] if fields[:2] == ["CWIC_COVERT", "settle"]] if None not in (done, later) else []
    wanted, twin = None, None
    if seat is not None and len(seat) > 8:
        year = int(seat[7])
        twin = cr.Book(book, fp.raw(seat[4]), carry=fp.raw(seat[8]), exposure=fp.raw(TURN_METER))
        twin.settle(year - 1, fp.raw(seat[2]))
        wanted = book_line("settle", year - 1, -1, twin)[:-2]
    report.add("T: the day after, the game's own daily pulse met a new year and settled the year before, once",
               wanted is not None and len(turn) == 1 and same_line(turn[0][:-2], wanted),
               f"{len(turn)} settlement(s)" + (f": {';'.join(turn[0])}" if turn else "") + ("" if after else "; no line of the day after"))
    report.add("T: the pulse then holds the new year, and the meter has lost the year's decay",
               None not in (after, twin) and after[2] == after[3] == seat[7] and fp.raw(after[4]) == twin.exposure,
               ";".join(after[2:]) if after else "no line")
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    args = parser.parse_args()
    if args.action == "write":
        book = cr.load()
        assert not cr.problems(book)
        for name, text in render(book).items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            # A text file is read by the game only with the byte-order mark.
            target.write_bytes(text.encode("utf-8-sig" if name.endswith(".yml") else "utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not check(args.path):
        sys.exit(1)


if __name__ == "__main__":
    main()
