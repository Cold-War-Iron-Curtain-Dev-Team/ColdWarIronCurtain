"""A test mod that takes a covert book through its steps inside the game, and the check of what it logged.

  covert_fixture.py write <folder> [--service sov]      write the test mod (a fixture: not part of the mod)
  covert_fixture.py check <game.log> [--service sov]    compare the game's lines with covert_reference.Book

There is one test mod a service (the United States unless --service names another); two may be loaded together.
The test mod runs once, on the first day the book exists, in the scope of the country that keeps it:
  P  a programme paid for in stages: a year the treasury cannot pay, the last stage, the research bonus it
     hands on, and its end. It runs first, while the country has no such bonus yet: the course in A hands on
     every programme's bonus, and the country keeps them (a test mod's leavings). Only where the cast names one;
  A  the course of the record, step by step, with a money scale that changes every year: every dated result
     handed on and every exposure of the record among its lines;
  B  a subsidy the treasury cannot pay, and a holding it cannot open;
  Q  each question of the pack: not put to a book that does not hold in service what it names; put and left
     unanswered, it takes the record's answer at the yearly settlement (a country the AI plays is asked by the
     book's own step and answers at once); each answer opens its own line and not the other's; the first answer
     stands; a payment the treasury cannot make leaves the answer standing. Only where the pack has questions.
     No page is shown to a person here: the page is met by hand afterwards (see below);
  C  the decision's own test of the treasury, at sums around the edge;
  X  an exposure of the record met with a low meter and with a high one: the years of silence, the effect that
     stops and comes back, the meter's fall. Only where the pack has exposures. An exposure with pages shows them
     to a person here and at the end of A: they stand on the screen afterwards, to be read and pressed by hand;
  S  a clean book (with the President's leave, for the United States), left for a person to look at;
  T  the stored year put one back, so that the next day's pulse, on the game's own clock, meets a new year:
     the day after, the fixture logs what the pulse made of it. A game run waits for that line (AFTER).
It also carries a copy of the decisions with every date gate set to the start of 1949, so the decisions can be
seen and pressed in a campaign that begins in May 1949, and one decision of its own in the last ledger that
runs the yearly settlement for the next year in turn, so a person can see a programme through its stages
without waiting years. Where the pack has questions it carries a copy of the tables too, with each question's
day set to the start of 1949: a person who brings into service what a question names is shown its page by the
book's own daily step on the next day. Nothing else differs from the mod's own files.
"""
import argparse
import re
import sys
from pathlib import Path

import build_covert as bc
import covert_reference as cr
import fixedpoint as fp

ONE = fp.SCALE
TURN_METER = "10"                                                # a meter for the pulse of the day after to decay
COURSE_CASH, SMALL_CASH = "1000", "10"
FIELDS = ("held", "retained", "paid", "returned", "exposure", "carry", "money")
# Who plays the parts, by service. label: the tag of the fixture's own log lines and the tail of its names.
#   paid     two holdings paid by the year, with the year each is opened in, and a modifier one of them gives
#   cash     the treasury before each of three settlements: neither can be paid, the smaller only, both
#   costly   a holding that costs something to open, and a year for it
#   staged   a programme paid for in stages and the year of its contract (part P), or None
#   struck   the exposure part X meets (its key), the holding it follows and a modifier that holding gives, or None
CASTS = {
    "usa": {"label": "CBFX", "paid": (("free_europe", 1949), ("congress", 1950)), "token": "propaganda_mission_factor",
            "cash": (("0.005", 1951), ("0.05", 1952), ("5", 1953)), "costly": ("insurance", 1962), "staged": ("u2", 1954),
            "struck": None},
    "sov": {"label": "CBFS", "paid": (("peace", 1949), ("fund", 1950)), "token": "propaganda_mission_factor",
            "cash": (("0.005", 1951), ("0.15", 1952), ("5", 1953)), "costly": ("wozchod", 1966), "staged": ("machines", 1981),
            "struck": ("paris_1983", "directorate", "research_speed_factor")},
    # The only holding of this book that costs something to open is the agreement paid for in stages. The exposure
    # looked at is the one whose holding no other exposure strikes: the buying offices are struck in 1986 and again
    # in 1989, inside the years part X looks at (seen in the game on 2026-12-23).
    "ddr": {"label": "CBFD", "paid": (("buying", 1969), ("party", 1971)), "token": "boost_ideology_mission_factor",
            "cash": (("0.005", 1972), ("0.05", 1973), ("5", 1974)), "costly": ("chip256", 1986), "staged": ("chip256", 1986),
            "struck": ("asbeck_1981", "fronts", "intel_network_gain_factor")},
    # Nothing in this book is paid for in stages. The film agency is struck once only, by the scandal.
    "saf": {"label": "CBFP", "paid": (("club", 1973), ("plan", 1974)), "token": "propaganda_mission_factor",
            "cash": (("0.001", 1975), ("0.005", 1976), ("5", 1977)), "costly": ("loan", 1974), "staged": None,
            "struck": ("scandal_1978", "upitn", "propaganda_mission_factor")},
}


class Cast:
    def __init__(self, book):
        self.book = book
        self.key, self.index = cr.service(book)
        self.names = bc.names(book)
        cast = CASTS[self.key]
        self.cast = cast
        self.tag = cr.tag(book)
        self.label = "CWIC_" + cast["label"]                     # CWIC_CBFX
        self.fx = "cwic_" + cast["label"].lower()                 # cwic_cbfx
        self.marker, self.after = self.label + ";complete", self.label + ";after"
        self.look = "CWIC_" + cast["label"].lower() + "_settle_next"
        tail = "" if self.index == 0 else "_" + self.key
        self.stem = f"zz_cwic_covert{tail}_fixture"
        title = "" if self.index == 0 else " " + self.key.capitalize()
        self.descriptor = f'name="CWIC Covert Book{title} Fixture"\nversion="1"\ndependencies={{\n\t"Cold War Iron Curtain Dev Build"\n}}\n'
        self.slot = {h.key: h.slot for h in cr.holdings(book)}
        self.holding = {h.key: h for h in cr.holdings(book)}

    def edge(self):
        """Six sums of treasury money around what the costly holding asks at a scale of 20."""
        cost = fp.multiply(self.holding[self.cast["costly"][0]].open_usd, fp.raw("20")) // ONE     # whole thousandths, rounded down
        return tuple(fp.show((cost + step) * ONE // 1000, 5).rstrip("0").rstrip(".") for step in range(-2, 4))


USA = Cast(cr.load())
TABLES_COPY = "common/scripted_effects/"
MARKER, AFTER, DESCRIPTOR, LOOK = USA.marker, USA.after, USA.descriptor, USA.look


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


def show(c, label, names, places=5):
    """Log the named variables under the fixture's own tag."""
    lines = [f"set_variable = {{ global.{c.fx}_{index} = {name} }}" for index, name in enumerate(names)]
    shown = ";".join(f"[?global.{c.fx}_{index}|{places}]" for index in range(len(names)))
    return [*lines, f'log = "{c.label};{label};{shown}"']


def part_a(c):
    lines = [f'log = "{c.label};begin;A"', f"{c.fx}_reset = yes", f"set_variable = {{ currentMoney = {COURSE_CASH} }}"]
    for step in cr.course_steps(c.book):
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        lines += set_scale(scale(year))
        if step[0] == "settle":
            lines += settle(step[1], ban=step[2])
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=step[1], open_year=step[2])
        elif step[0] == "close":
            lines += call("cwic_cb_end", slot=step[1], close_year=step[2])
        elif step[0] == "answer":
            lines += call("cwic_cb_answer", question=step[1], choice=step[2])
        elif step[0] == "leave":
            lines.append(f"add_to_variable = {{ cwic_vc_covert_exposure = {cr.LEAVE_ADDS} }}")
        else:
            lines.append(f"subtract_from_variable = {{ cwic_vc_covert_exposure = {cr.PRESS_TAKES} }}")
    lines += show(c, "effects", [f"cwic_cb_mod_{token}" for token in cr.MODIFIERS])
    lines += [f"if = {{ limit = {{ has_dynamic_modifier = {{ modifier = {c.names.modifier} }} }} log = \"{c.label};modifier;1\" }}",
              f"else = {{ log = \"{c.label};modifier;0\" }}",
              f'log = "{c.label};end;A"']
    return lines


def part_b(c):
    (first, first_year), (second, second_year) = c.cast["paid"]
    costly, costly_year = c.cast["costly"]
    slots = (c.slot[first], c.slot[second])
    lines = [f'log = "{c.label};begin;B"', f"{c.fx}_reset = yes", f"set_variable = {{ currentMoney = {SMALL_CASH} }}", *set_scale(fp.raw("20")),
             *call("cwic_cb_open", slot=slots[0], open_year=first_year), *call("cwic_cb_open", slot=slots[1], open_year=second_year)]
    for cash, year in c.cast["cash"]:
        lines += [f"set_variable = {{ currentMoney = {cash} }}", *settle(year)]
        names = [f"cwic_cb_unpaid^{slot}" for slot in slots]
        lines += [f"set_variable = {{ global.{c.fx}_{index} = {name} }}" for index, name in enumerate(names)]
        lines.append(f"set_variable = {{ global.{c.fx}_9 = cwic_cb_mod_{c.cast['token']} }}")
        lines.append(f'log = "{c.label};unpaid;[?global.{c.fx}_0|0];[?global.{c.fx}_1|0];[?global.{c.fx}_9|5]"')
    lines += ["set_variable = { currentMoney = 0 }", *call("cwic_cb_open", slot=c.slot[costly], open_year=costly_year),
              f"set_variable = {{ global.{c.fx}_0 = cwic_cb_state^{c.slot[costly]} }}", f'log = "{c.label};refused;[?global.{c.fx}_0|0]"',
              f'log = "{c.label};end;B"']
    return lines


def stage_log(c, slot, token):
    return show(c, "stage", (f"cwic_cb_built^{slot}", f"cwic_cb_served^{slot}", f"cwic_cb_unpaid^{slot}", f"cwic_cb_mod_{token}",
                             "cwic_cb_serving", "cwic_cb_building", "cwic_cb_paid_tech"))


def bonus_log(c, label, category):
    return [f'if = {{ limit = {{ has_tech_bonus = {{ category = {category} }} }} log = "{c.label};bonus;{label};1" }}',
            f'else = {{ log = "{c.label};bonus;{label};0" }}']


def staged_token(c, holding):
    """The effect a programme's lines show: its own first one, or the cast's where it has none (shown as 0 throughout)."""
    return next(iter(holding.effects), c.cast["token"])


def programme_steps(c):
    """Part P as steps: ("open" | "end" | "settle", year), ("cash", sum), ("stage",), ("bonus", label)."""
    key, opened = c.cast["staged"]
    yield ("cash", SMALL_CASH)
    yield ("bonus", "before")
    yield ("open", opened)
    yield ("settle", opened)            # the year of the contract: no stage
    yield ("stage",)
    yield ("cash", "0.0001")
    yield ("settle", opened + 1)        # a stage the treasury cannot pay: a year lost
    yield ("stage",)
    yield ("cash", "5")
    year = opened + 2
    for _ in c.holding[key].stages:
        yield ("settle", year)
        yield ("stage",)
        year += 1
    yield ("bonus", "after")
    yield ("end", year)
    yield ("stage",)


def part_p(c):
    if not c.cast["staged"]:
        return []
    holding = c.holding[c.cast["staged"][0]]
    token = staged_token(c, holding)
    lines = [f'log = "{c.label};begin;P"', f"{c.fx}_reset = yes", *set_scale(fp.raw("20"))]
    for step in programme_steps(c):
        if step[0] == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
        elif step[0] == "bonus":
            lines += bonus_log(c, step[1], holding.handover)
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=holding.slot, open_year=step[1])
        elif step[0] == "end":
            lines += call("cwic_cb_end", slot=holding.slot, close_year=step[1])
        elif step[0] == "settle":
            lines += settle(step[1])
        else:
            lines += stage_log(c, holding.slot, token)
    lines.append(f'log = "{c.label};end;P"')
    return lines


def question_steps(c):
    """Part Q as steps, for each question of the pack in turn:
    ("reset",), ("cash", sum), ("ask",), ("put", number), ("answer", number, choice), ("open", slot, year),
    ("settle", year), ("look", number).

    First the record's answer: the question is not put to an empty book; with what it names in service it is put,
    and the next settlement gives it the record's answer; the record's line can then be contracted for and the
    other cannot; a second answer changes nothing. Then the other answer, given as the page gives it, and its
    line; an answer the question does not have changes nothing. Last the record's answer to an empty treasury."""
    for q in cr.questions(c.book):
        other = 3 - q.record
        gated = [h for h in cr.holdings(c.book) if h.gate is not None and h.gate[0] == q.number - 1]
        needs = [cr.holdings(c.book)[slot] for slot in q.needs]
        start = max(h.open_day.year for h in needs)

        def in_service():
            """Sign what the question names and settle until all of it serves -> the year after the last settlement."""
            for h in needs:
                yield ("open", h.slot, start)
            for year in range(start, start + max(len(h.stages) for h in needs) + 1):
                yield ("settle", year)

        ready = start + max(len(h.stages) for h in needs) + 1
        yield ("reset",)
        yield ("cash", COURSE_CASH)
        yield ("ask",)
        yield ("look", q.number)
        yield from in_service()
        yield ("put", q.number)
        yield ("look", q.number)
        yield ("settle", ready)
        yield ("look", q.number)
        for h in gated:
            yield ("open", h.slot, ready + 1)
        yield ("answer", q.number, other)
        yield ("look", q.number)

        yield ("reset",)
        yield ("cash", COURSE_CASH)
        yield from in_service()
        yield ("answer", q.number, 3)
        yield ("answer", q.number, other)
        yield ("look", q.number)
        for h in gated:
            yield ("open", h.slot, ready + 1)
        yield ("look", q.number)

        yield ("reset",)
        yield ("cash", COURSE_CASH)
        yield from in_service()
        yield ("cash", "0")
        yield ("answer", q.number, q.record)
        yield ("look", q.number)


def question_look(c, number):
    """What a look of part Q logs: the question put, its answer, the lines the answers open, the programmes' money."""
    gated = [h.slot for h in cr.holdings(c.book) if h.gate is not None and h.gate[0] == number - 1]
    return [f"cwic_cb_asked^{number - 1}", f"cwic_cb_answered^{number - 1}", *(f"cwic_cb_state^{slot}" for slot in gated), "cwic_cb_paid_tech",
            *(["cwic_cb_ui_paid_book", "cwic_vc_covert_exposure", "cwic_cb_mod_propaganda_mission_factor"] if c.key == "usa" else [])]


def part_q(c):
    if not cr.questions(c.book):
        return []
    lines = [f'log = "{c.label};begin;Q"', *set_scale(fp.raw("20")),
             f'if = {{ limit = {{ is_ai = yes }} log = "{c.label};who;1" }}', f'else = {{ log = "{c.label};who;0" }}']
    for step in question_steps(c):
        if step[0] == "reset":
            lines.append(f"{c.fx}_reset = yes")
        elif step[0] == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
        elif step[0] == "ask":
            lines.append("cwic_cb_maybe_ask = yes")
        elif step[0] == "put":
            # A country the AI plays is asked by the book's own step. A person would be shown the page: here the
            # mark the step leaves is set by hand, so no page waits on the screen when the fixture is done.
            lines += ["if = { limit = { is_ai = yes } cwic_cb_maybe_ask = yes }",
                      f"else = {{ set_variable = {{ cwic_cb_asked^{step[1] - 1} = 1 }} }}"]
        elif step[0] == "answer":
            lines += call("cwic_cb_answer", question=step[1], choice=step[2])
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=step[1], open_year=step[2])
        elif step[0] == "settle":
            lines += settle(step[1])
        else:
            lines += show(c, "asked", question_look(c, step[1]))
    lines.append(f'log = "{c.label};end;Q"')
    return lines


def part_c(c):
    costly = c.holding[c.cast["costly"][0]]
    lines = [f'log = "{c.label};begin;C"', f"{c.fx}_reset = yes", *set_scale(fp.raw("20"))]
    for cash in c.edge():
        lines += [f"set_variable = {{ currentMoney = {cash} }}", f"set_temp_variable = {{ cwic_cb_due = {bc.num(costly.open_usd)} }}",
                  f"if = {{ limit = {{ cwic_cb_can_pay = yes }} log = \"{c.label};can;{cash};1\" }}",
                  f"else = {{ log = \"{c.label};can;{cash};0\" }}"]
    lines.append(f'log = "{c.label};end;C"')
    return lines


def strike_steps(c):
    """Part X as steps: ("reset",), ("open", year), ("meter", value), ("settle", year), ("look",). The exposure is
    met twice, once with the meter at its mark (the mild case) and once above it, and each time the book is
    settled on until the holding gives its effect again and one year more."""
    key, held, _ = c.cast["struck"]
    exposure = next(e for e in cr.exposures(c.book) if e.key == key)
    holding = c.holding[held]
    opened = max(holding.open_day.year, exposure.year - 2)
    for above in (False, True):
        yield ("reset",)
        yield ("open", opened)
        for year in range(opened, exposure.year):
            yield ("settle", year)
        # What the year's own settlement adds and takes is undone by setting the meter just before the strike reads it:
        # the mark itself for the mild case, a little more for the severe.
        yield ("meter", exposure, above)
        yield ("settle", exposure.year)
        yield ("look",)
        for year in range(exposure.year + 1, exposure.year + exposure.severe + 3):
            yield ("settle", year)
            yield ("look",)


def strike_meter(c, exposure, above):
    """The meter to set before the settlement of the exposure's year so that the strike finds it at its mark, or
    one above it: the year's own weights and decay are taken out beforehand."""
    held = c.cast["struck"][1]
    wanted = exposure.above + (ONE if above else 0)
    return wanted - c.holding[held].weight + cr.decay(c.book)


def part_x(c):
    if not c.cast["struck"]:
        return []
    _, held, token = c.cast["struck"]
    slot = c.slot[held]
    lines = [f'log = "{c.label};begin;X"', *set_scale(fp.raw("20"))]
    for step in strike_steps(c):
        if step[0] == "reset":
            lines += [f"{c.fx}_reset = yes", f"set_variable = {{ currentMoney = {COURSE_CASH} }}"]
        elif step[0] == "open":
            lines += call("cwic_cb_open", slot=slot, open_year=step[1])
        elif step[0] == "meter":
            lines.append(f"set_variable = {{ cwic_vc_covert_exposure = {bc.num(strike_meter(c, step[1], step[2]))} }}")
        elif step[0] == "settle":
            lines += settle(step[1])
        else:
            lines += show(c, "dark", (f"cwic_cb_dark^{slot}", f"cwic_cb_mod_{token}", "cwic_cb_last_strike", "cwic_vc_covert_exposure"))
    lines.append(f'log = "{c.label};end;X"')
    return lines


def render(book):
    c = Cast(book)
    fx, label = c.fx, c.label
    usa = c.key == "usa"
    effects = [
        "# Generated by _tools/venture_capital/covert_fixture.py. A test fixture: not part of the mod.",
        "",
        "# An empty book, no carry, a still meter, no ban.",
        f"{fx}_reset = {{",
        *(f"\tclear_array = cwic_cb_{name}" for name in bc.ARRAYS + (bc.QUESTION_ARRAYS if cr.questions(book) else ())),
        "\tset_variable = { cwic_cb_retained = 0 }",
        "\tset_variable = { cwic_cb_paid = 0 }",
        "\tset_variable = { cwic_cb_paid_tech = 0 }",
        "\tset_variable = { cwic_cb_returned = 0 }",
        "\tset_variable = { cwic_cb_last_strike = 0 }",
        "\tset_variable = { cwic_vc_carry = 0 }",
        "\tset_variable = { cwic_vc_covert_exposure = 0 }",
        *([f"\tclr_country_flag = cwic_cb_{flag}" for flag in
           ("rfa_transmitters", "funded_afme", "funded_usnsa", "funded_encounter",
            "katzenbach_pending", "katzenbach_complied", "katzenbach_continued")] if usa else []),
        "\tclr_global_flag = cwic_vc_church_committee_ban",
        "\tcwic_cb_sync = yes",
        "}",
        "",
        f"{fx}_run = {{",
        f"\tset_variable = {{ global.{fx}_money = currentMoney }}",
        f"\tset_variable = {{ global.{fx}_carry = cwic_vc_carry }}",
        f"\tset_variable = {{ global.{fx}_meter = cwic_vc_covert_exposure }}",
        f"\tset_variable = {{ global.{fx}_k = global.cwic_cb_k }}",
        f"\tset_variable = {{ global.{fx}_0 = 0 }}",
        f"\tif = {{ limit = {{ has_country_flag = cwic_vc_has_positions }} set_variable = {{ global.{fx}_0 = 1 }} }}",
        f"\tset_variable = {{ global.{fx}_1 = 0 }}",
        f"\tif = {{ limit = {{ has_global_flag = cwic_vc_church_committee_ban }} set_variable = {{ global.{fx}_1 = 1 }} }}",
        f"\tset_variable = {{ global.{fx}_2 = cwic_cb_service }}",
        f'\tlog = "{label};seat;[?global.{fx}_k|5];[?global.cwic_stock_k|5];[?global.{fx}_money|5];[?global.{fx}_0|0];[?global.{fx}_1|0];[?global.year|0];[?global.{fx}_carry|5];[?global.{fx}_2|0]"',
        "",
        *("\t" + line for part in (part_p(c), part_a(c), part_b(c), part_q(c), part_c(c), part_x(c)) if part for line in [*part, ""]),
        "\t# S. A clean book, the treasury and the scale as they were" + (", with the President's leave." if usa else "."),
        f"\t{fx}_reset = yes",
        f"\tset_variable = {{ currentMoney = global.{fx}_money }}",
        f"\tset_variable = {{ cwic_vc_carry = global.{fx}_carry }}",
        f"\tset_variable = {{ cwic_vc_covert_exposure = global.{fx}_meter }}",
        f"\tset_variable = {{ global.cwic_cb_k = global.{fx}_k }}",
        *(["\tset_country_flag = cwic_vc_covert_channel_authorized"] if usa else []),
        "",
        "\t# T. A meter to decay and the stored year put one back: tomorrow's pulse meets a new year and must settle.",
        f"\tset_variable = {{ cwic_vc_covert_exposure = {TURN_METER} }}",
        "\tset_variable = { global.cwic_cb_year = global.year }",
        "\tsubtract_from_variable = { global.cwic_cb_year = 1 }",
        f"\tset_variable = {{ global.{fx}_day = global.cwic_stock_day }}",
        f'\tlog = "{c.marker}"',
        "}",
        "",
        "# The day after: what the pulse made of the new year, then the meter as it was.",
        f"{fx}_after = {{",
        f"\tset_variable = {{ global.{fx}_0 = cwic_vc_covert_exposure }}",
        f'\tlog = "{c.after};[?global.cwic_cb_year|0];[?global.year|0];[?global.{fx}_0|5]"',
        f"\tset_variable = {{ cwic_vc_covert_exposure = global.{fx}_meter }}",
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
        f"\t\t\t\t\ttag = {c.tag}",
        f"\t\t\t\t\tNOT = {{ has_global_flag = {fx}_done }}",
        "\t\t\t\t\thas_country_flag = cwic_cb_has_book",
        "\t\t\t\t\tcheck_variable = { global.cwic_cb_k > 0 }",
        "\t\t\t\t}",
        f"\t\t\t\tset_global_flag = {fx}_done",
        f"\t\t\t\t{fx}_run = yes",
        "\t\t\t}",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {c.tag}",
        f"\t\t\t\t\thas_global_flag = {fx}_done",
        f"\t\t\t\t\tNOT = {{ has_global_flag = {fx}_after }}",
        f"\t\t\t\t\tNOT = {{ check_variable = {{ global.{fx}_day = global.cwic_stock_day }} }}",
        "\t\t\t\t}",
        f"\t\t\t\tset_global_flag = {fx}_after",
        f"\t\t\t\t{fx}_after = yes",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    look = "\n".join([
        "# Generated by _tools/venture_capital/covert_fixture.py. A test fixture: not part of the mod.",
        "# One more decision in the last ledger: the yearly settlement for the next year in turn, starting with",
        "# the year after the campaign's own, so that a programme signed today is paid its first stage at once.",
        f"{c.names.ledgers[cr.ledgers(book)[-1]][0]} = {{",
        f"\t{c.look} = {{",
        "\t\ticon = generic_research",
        f"\t\tallowed = {{ original_tag = {c.tag} }}",
        f"\t\tvisible = {{ has_global_flag = {fx}_done }}",
        "\t\tai_will_do = { factor = 0 }",
        "\t\tcomplete_effect = {",
        f"\t\t\tcustom_effect_tooltip = {c.look}_tt",
        "\t\t\thidden_effect = {",
        "\t\t\t\tif = {",
        f"\t\t\t\t\tlimit = {{ NOT = {{ check_variable = {{ global.{fx}_look > 0 }} }} }}",
        f"\t\t\t\t\tset_variable = {{ global.{fx}_look = global.year }}",
        f"\t\t\t\t\tadd_to_variable = {{ global.{fx}_look = 1 }}",
        "\t\t\t\t}",
        f"\t\t\t\tset_temp_variable = {{ cwic_cb_year = global.{fx}_look }}",
        "\t\t\t\tcwic_cb_settle_year = yes",
        f"\t\t\t\tadd_to_variable = {{ global.{fx}_look = 1 }}",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    said = "\n".join([
        "l_english:",
        f' {c.look}:0 "TEST MOD: settle the next year"',
        f' {c.look}_desc:0 "Not part of the mod. Runs the yearly settlement of the book for the next year in turn, so that a programme can be seen through its stages without waiting."',
        f' {c.look}_tt:0 "The book is settled for one more year."',
        "",
    ])
    files = {
        "descriptor.mod": c.descriptor,
        f"common/scripted_effects/{c.stem}_effects.txt": "\n".join(effects),
        f"common/on_actions/{c.stem}_on_actions.txt": actions,
        # The same file name as the mod's, so this copy takes its place: every date gate at the start of 1949.
        "common/decisions/" + c.names.decisions.name: bc.build_decisions(book, lift_dates=True),
        f"common/decisions/{c.stem}_decisions.txt": look,
        f"localisation/english/{c.stem}_l_english.yml": said,
    }
    if cr.questions(book):
        # The tables too, for the day of each question.
        files[TABLES_COPY + c.names.tables.name] = bc.build_tables(book, lift_dates=True)
    return files


# --- Reading the log ---------------------------------------------------------------------------------------------

def read_log(path, c):
    """The fixture's parts: its own lines, and the book's lines of its own service (the last field of each)."""
    parts, current = {"": []}, ""
    tag = c.label.split("_", 1)[1]
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(rf"(CWIC_(?:{tag}|COVERT);.*)$", line)
        if not match:
            continue
        fields = match[1].strip().split(";")
        if fields[0] == "CWIC_COVERT" and fields[-1] != str(c.index):
            continue
        if fields[:2] == [c.label, "begin"]:
            current = fields[2]
            parts[current] = []
        elif fields[:2] == [c.label, "end"]:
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


def book_line(c, kind, year, slot, twin):
    values = (twin.held() * ONE, twin.retained, twin.paid, twin.returned, twin.exposure, twin.carry, twin.money)
    return ["CWIC_COVERT", kind, str(year), str(slot), *(fp.show(value, 0 if index == 0 else 5) for index, value in enumerate(values)),
            str(c.index)]


def event_lines(c, events):
    """The lines the script logs beside those of the book: deliveries, dated results, exposures, answers."""
    return [["CWIC_COVERT", *(str(field) for field in event), str(c.index)] for event in events]


def same_line(logged, expected):
    """Words equal, numbers equal as counts: the game may print fewer trailing digits than the reference."""
    if len(logged) != len(expected) or logged[:2] != expected[:2]:
        return False
    return all(fp.raw(a) == fp.raw(b) for a, b in zip(logged[2:], expected[2:]))


def settled(c, twin, year, k, ban=False):
    """Settle the twin for a year and give the lines the script logs for it."""
    before = len(twin.events)
    twin.settle(year, k, ban=ban)
    return [*event_lines(c, twin.events[before:]), book_line(c, "settle", year, -1, twin)]


def expected_course(c):
    twin = cr.Book(c.book, fp.raw(COURSE_CASH))
    lines = []
    for step in cr.course_steps(c.book):
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        k = scale(year)
        if step[0] == "settle":
            lines += settled(c, twin, step[1], k, ban=step[2])
        elif step[0] == "open":
            twin.open(step[1], step[2], k)
            lines.append(book_line(c, "open", step[2], step[1], twin))
        elif step[0] == "close":
            twin.close(step[1], step[2], k)
            lines.append(book_line(c, "end", step[2], step[1], twin))
        elif step[0] == "answer":
            lines += answered(c, twin, step[1], step[2], k)
        elif step[0] == "leave":
            twin.exposure += fp.raw(cr.LEAVE_ADDS)
        else:
            twin.exposure -= fp.raw(cr.PRESS_TAKES)
    return twin, lines


def answered(c, twin, number, choice, k):
    """Give the twin an answer and give the line the script logs for it, if it took the answer."""
    before = len(twin.events)
    twin.answer(number, choice, k)
    return event_lines(c, twin.events[before:])


def expected_questions(c, ai):
    """The lines of part Q for a country a person plays, or one the AI plays, and what was seen on the way:
    (lines, the answer that stood at each look, the lines an answer opened by slot)."""
    k = fp.raw("20")
    twin, lines, stood, opened = None, [[c.label, "who", "1" if ai else "0"]], [], []
    for step in question_steps(c):
        if step[0] == "reset":
            twin = cr.Book(c.book, 0)
        elif step[0] == "cash":
            twin.money = fp.raw(step[1])
        elif step[0] == "ask":
            # Any day: nothing the question names is in service.
            for q in twin.questions:
                assert twin.ask(q.number, q.day, k, human=not ai) is None
        elif step[0] == "put":
            q = twin.questions[step[1] - 1]
            before = len(twin.events)
            assert twin.ask(q.number, q.day, k, human=not ai) == ("answer" if ai else "page")
            lines += event_lines(c, twin.events[before:])
        elif step[0] == "answer":
            lines += answered(c, twin, step[1], step[2], k)
        elif step[0] == "open":
            if twin.open(step[1], step[2], k):
                lines.append(book_line(c, "open", step[2], step[1], twin))
                if twin.holdings[step[1]].gate is not None:
                    opened.append(step[1])
        elif step[0] == "settle":
            lines += settled(c, twin, step[1], k)
        else:
            number = step[1]
            gated = [h.slot for h in twin.holdings if h.gate is not None and h.gate[0] == number - 1]
            values = (twin.asked[number - 1], twin.answered[number - 1], *(twin.state[slot] for slot in gated), twin.paid_tech)
            if c.key == "usa":
                values += (twin.paid - twin.paid_tech, twin.exposure, twin.effects()["propaganda_mission_factor"])
            lines.append([c.label, "asked", *(fp.show(value, 5) for value in values)])
            stood.append(twin.answered[number - 1] // ONE)
    return lines, stood, opened


def expected_unpaid(c):
    (first, first_year), (second, second_year) = c.cast["paid"]
    costly, costly_year = c.cast["costly"]
    slots = (c.slot[first], c.slot[second])
    k = fp.raw("20")
    twin = cr.Book(c.book, fp.raw(SMALL_CASH))
    lines = []
    for slot, year in zip(slots, (first_year, second_year)):
        twin.open(slot, year, k)
        lines.append(book_line(c, "open", year, slot, twin))
    for cash, year in c.cast["cash"]:
        twin.money = fp.raw(cash)
        lines += settled(c, twin, year, k)
        lines.append([c.label, "unpaid", fp.show(twin.unpaid[slots[0]], 0), fp.show(twin.unpaid[slots[1]], 0),
                      fp.show(twin.effects()[c.cast["token"]], 5)])
    twin.money = 0
    opened = twin.open(c.slot[costly], costly_year, k)
    lines.append([c.label, "refused", "1" if opened else "0"])
    return lines


def expected_programme(c):
    holding = c.holding[c.cast["staged"][0]]
    token = staged_token(c, holding)
    slot, k = holding.slot, fp.raw("20")
    twin = cr.Book(c.book, 0)
    lines = []
    for step in programme_steps(c):
        if step[0] == "cash":
            twin.money = fp.raw(step[1])
        elif step[0] == "bonus":
            lines.append([c.label, "bonus", step[1], "1" if twin.delivered else "0"])
        elif step[0] == "open":
            twin.open(slot, step[1], k)
            lines.append(book_line(c, "open", step[1], slot, twin))
        elif step[0] == "end":
            twin.close(slot, step[1], k)
            lines.append(book_line(c, "end", step[1], slot, twin))
        elif step[0] == "settle":
            lines += settled(c, twin, step[1], k)
        else:
            values = (twin.built[slot], twin.served[slot], twin.unpaid[slot], twin.effects()[token],
                      twin.serving() * ONE, twin.building() * ONE, twin.paid_tech)
            lines.append([c.label, "stage", *(fp.show(value, 5) for value in values)])
    return twin, lines


def expected_strike(c):
    """The lines of part X, and the strikes it met as (severe, years of silence seen)."""
    _, held, token = c.cast["struck"]
    slot, k = c.slot[held], fp.raw("20")
    twin, lines, met = None, [], []
    for step in strike_steps(c):
        if step[0] == "reset":
            twin = cr.Book(c.book, fp.raw(COURSE_CASH))
        elif step[0] == "open":
            twin.open(slot, step[1], k)
            lines.append(book_line(c, "open", step[1], slot, twin))
        elif step[0] == "meter":
            twin.exposure = strike_meter(c, step[1], step[2])
        elif step[0] == "settle":
            before = len(twin.events)
            lines += settled(c, twin, step[1], k)
            met += [(event[3], twin.dark[slot] // ONE) for event in twin.events[before:] if event[0] == "strike"]
        else:
            lines.append([c.label, "dark", *(fp.show(value, 5) for value in
                                             (twin.dark[slot], twin.effects()[token], twin.last_strike, twin.exposure))])
    return lines, met


def same_lines(logged, wanted):
    """(equal, detail) for two lists of log lines; a line of words alone is compared as words."""
    def same(a, b):
        return a == b if b[1] in ("bonus", "who") else same_line(a, b)
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same(a, b)]
    detail = f"{len(logged)} lines" + (f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}" if wrong else "")
    return len(logged) == len(wanted) and not wrong, detail


def check(path, book=None):
    book = cr.load() if book is None else book
    c = Cast(book)
    parts = read_log(path, c)
    report = Report()
    outside = parts.get("", [])
    seat = next((fields for fields in outside if fields[:2] == [c.label, "seat"]), None)
    report.add("the book was seated and its scale read from the market's", seat is not None and fp.raw(seat[2]) > 0 and fp.raw(seat[2]) == fp.raw(seat[3]),
               f"scale {seat[2]}, treasury {seat[4]}, year {seat[7]}" if seat else "no line")
    report.add("the country had no venture stakes and no ban at the start, as the reference assumes", seat is not None and seat[5:7] == ["0", "0"])
    report.add("the country keeps the book of its own service", seat is not None and len(seat) > 9 and seat[9] == str(c.index),
               f"service {seat[9]}" if seat is not None and len(seat) > 9 else "no field")
    report.add("the fixture ran to its end", any(fields[:2] == [c.label, "complete"] for fields in outside))

    twin, wanted = expected_course(c)
    logged = [fields for fields in parts.get("A", []) if fields[0] == "CWIC_COVERT"]
    passed, detail = same_lines(logged, wanted)
    report.add(f"A: the course of the record, {len(wanted)} lines, every figure as the reference has it", passed, detail)
    kinds = [event[0] for event in twin.events]
    wanted_kinds = {"deliver": sum(1 for h in twin.holdings if h.stages and not h.off_record), "yield": sum(len(h.yields) for h in twin.holdings),
                    "strike": len(twin.exposures), "answer": len(twin.questions)}
    report.add("A: on the record's course every programme is delivered, every dated result handed on, every exposure met and every question answered",
               all(kinds.count(kind) == count for kind, count in wanted_kinds.items()) and len(twin.events) == sum(wanted_kinds.values()),
               ", ".join(f"{kinds.count(kind)} of {count} {kind}" for kind, count in wanted_kinds.items()))
    effects = next((fields for fields in parts.get("A", []) if fields[:2] == [c.label, "effects"]), None)
    report.add("A: the effects left at the end are those of the holdings still held and paid",
               effects is not None and [fp.raw(text) for text in effects[2:]] == list(twin.effects().values()))
    modifier = next((fields for fields in parts.get("A", []) if fields[:2] == [c.label, "modifier"]), None)
    report.add("A: the modifier is on the country exactly while something is held",
               modifier is not None and modifier[2] == ("1" if twin.held() else "0"))

    passed, detail = same_lines(parts.get("B", []), expected_unpaid(c))
    report.add("B: an unpaid subsidy stops the effect until it is paid, and an empty treasury opens nothing", passed, detail)

    if cr.questions(book):
        logged = parts.get("Q", [])
        ai = [c.label, "who", "1"] in logged
        wanted, stood, opened = expected_questions(c, ai)
        passed, detail = same_lines(logged, wanted)
        who = "the AI's country is asked by the book's own step and answers at once" if ai else "left unanswered, it takes the record's answer at the settlement"
        report.add(f"Q: a question is not put to a book without what it names in service; {who}; the first answer stands", passed, detail)
        lines_of = {(h.gate[0] + 1, h.gate[1]): h.slot for h in cr.holdings(book) if h.gate is not None}
        each = all(lines_of.get((q.number, choice)) in opened for q in cr.questions(book) for choice in (1, 2)
                   if (q.number, choice) in lines_of)
        report.add("Q: each answer opens its own line and not the other's", each and len(opened) == len(set(opened)) == len(lines_of),
                   f"answers seen {stood}, lines opened {opened}")

    costly = c.holding[c.cast["costly"][0]]
    wanted = []
    for cash in c.edge():
        twin = cr.Book(book, fp.raw(cash))
        wanted.append([c.label, "can", cash, "1" if twin.can_pay(costly.open_usd, fp.raw("20")) else "0"])
    logged = parts.get("C", [])
    report.add("C: the decision's test of the treasury answers as the reference at every sum around the edge",
               logged == wanted, " ".join(fields[3] for fields in logged) + " / " + " ".join(fields[3] for fields in wanted))
    report.add("C: the edge is met from both sides", {fields[3] for fields in wanted} == {"0", "1"})

    if c.cast["staged"]:
        twin, wanted = expected_programme(c)
        passed, detail = same_lines(parts.get("P", []), wanted)
        report.add("P: a programme is paid for in stages, loses a year the treasury cannot pay, and serves with the last",
                   passed, detail)
        bonus = {fields[2]: fields[3] for fields in parts.get("P", []) if fields[:2] == [c.label, "bonus"]}
        report.add("P: the country holds the research bonus after the delivery and not before",
                   bonus == {"before": "0", "after": "1"} and len(twin.delivered) == 1, f"{bonus}")

    if c.cast["struck"]:
        wanted, met = expected_strike(c)
        passed, detail = same_lines(parts.get("X", []), wanted)
        report.add("X: an exposure silences the holding it names, the effect stops and comes back, and the meter falls", passed, detail)
        exposure = next(e for e in cr.exposures(book) if e.key == c.cast["struck"][0])
        report.add("X: the meter at the mark gives the mild case and one above it the severe",
                   met == [(0, exposure.mild), (1, exposure.severe)], f"{met}")

    # T. Between the fixture's last line and the line of the day after, the game's own pulse has settled once.
    # The treasury and the carry are the campaign's own by then and may have moved overnight: they are not compared.
    done = next((index for index, fields in enumerate(outside) if fields[:2] == [c.label, "complete"]), None)
    later = next((index for index, fields in enumerate(outside) if fields[:2] == [c.label, "after"]), None)
    after = outside[later] if later is not None else None
    turn = [fields for fields in outside[done + 1:later] if fields[:2] == ["CWIC_COVERT", "settle"]] if None not in (done, later) else []
    wanted, twin = None, None
    if seat is not None and len(seat) > 8:
        year = int(seat[7])
        twin = cr.Book(book, fp.raw(seat[4]), carry=fp.raw(seat[8]), exposure=fp.raw(TURN_METER))
        twin.settle(year - 1, fp.raw(seat[2]))
        wanted = book_line(c, "settle", year - 1, -1, twin)[:-3]
    report.add("T: the day after, the game's own daily pulse met a new year and settled the year before, once",
               wanted is not None and len(turn) == 1 and same_line(turn[0][:-3], wanted),
               f"{len(turn)} settlement(s)" + (f": {';'.join(turn[0])}" if turn else "") + ("" if after else "; no line of the day after"))
    report.add("T: the pulse then holds the new year, and the meter has lost the year's decay",
               None not in (after, twin) and after[2] == after[3] == seat[7] and fp.raw(after[4]) == twin.exposure,
               ";".join(after[2:]) if after else "no line")
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    parser.add_argument("--service", default=cr.SERVICES[0], choices=cr.SERVICES, help="whose book (default: the United States)")
    args = parser.parse_args()
    book = cr.load(args.service)
    if args.action == "write":
        assert not cr.problems(book)
        for name, text in render(book).items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            # A text file is read by the game only with the byte-order mark.
            target.write_bytes(text.encode("utf-8-sig" if name.endswith(".yml") else "utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not check(args.path, book):
        sys.exit(1)


if __name__ == "__main__":
    main()
