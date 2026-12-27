"""The State and the Market inside the game: a test mod that takes its three ledgers through their steps, and the check
of what it logged.

  py -3.9 fixture_state.py write <folder> [--dates]   write the test mod (a fixture: not part of the mod)
  py -3.9 fixture_state.py check <game.log>           play the same courses in state_reference and compare each figure

Load the test mod after Cold War Iron Curtain and let a new campaign run for three days, from 1949 or 1980.
  Day 1. The game's own pulse has opened the ledgers: the fixture logs them as they stand (seat). Then, in the scope
         of each country, it plays the courses of COURSES: the record's own, one of chance (steps in any order, prices
         away from the record, a treasury that runs dry) and the rare cases that chance does not reach. After every
         move it logs the whole ledger. Then it empties the ledgers and puts back what the courses changed.
  Day 2. The pulse has opened the ledgers again: they must stand as before (after). The stored year is put one back.
  Day 3. The pulse has met a new year and has settled the year before, once (settled).
A course sets the day, the year and the market's quotes itself. It is written as an array of numbers, five to a move
(MOVES), and one loop a ledger plays it, so that each step of the engine is called from one place. The two steps of
the engine that read the game's own year and whether the country is an AI are copied from the shipped text with those
two words replaced (in_a_course).
The mod's decisions are replaced by a copy without their dates, so that all of them can be seen and pressed in a
campaign that begins in 1949; --dates keeps them as they are. Three more decisions settle the next year in turn.
The run leaves stability a few points lower in the United Kingdom and the United States: throw the campaign away.
"""
import argparse
import datetime as dt
import random
import re
import sys
from functools import lru_cache
from pathlib import Path

import build_state as bs
import engine_reference as er
import fixedpoint as fp
import state_reference as sr
from history_path import game_day, week_of

ONE = fp.SCALE
DATA = sr.load()
PACK = sr.Pack(DATA)
START = dt.date(1949, 5, 23)
TIMER = "global.CWIC_CORP_chrysler_shock_timer"
WARNINGS = ("cwic_stock_market_tremor", "cwic_stock_financial_panic")
LEVELS = [f"Privatisation_Level{n}" for n in range(7)]         # the British tree's own ladder (sr.TREE steps it)
KEY_OF = {asset["slot"]: key for key, asset in sr.market().assets.items()}
# The listings the ledgers look at: the three baskets and the share a guarantee is called on.
LOOKED_AT = sorted({t.asset for t in PACK.tranches} | {e.share for e in PACK.entries if e.share is not None}
                   | {sr.market().assets[key]["slot"] for key in sr.FUND_ASSETS})
HOST = {slot: next(tag for tag in ("USA", "ENG", "JAP") if slot in sr.host_slots(tag)) for slot in LOOKED_AT}
HOSTS = sorted(set(HOST.values()))
# The moves of a course, by the number the tape gives them, and those after which the ledger is logged.
MOVES = ("begin", "now", "scale", "money", "economy", "price", "warn", "default", "others_hold", "shut", "cash", "do", "day", "settle", "week")
LOGGED = ("begin", "do", "day", "settle", "week")


# --- the moves ----------------------------------------------------------------------------------------------------
class Play:
    """A course of one ledger. The reference makes every move, and the tape keeps it: numbers() writes it for the game
    and replay() plays it again. test_state.Pair makes the same moves in the shipped script as well.

    held is the cash the economy holds for trade bills; None lets the course say (a game has its own)."""

    difference = None

    def __init__(self, tag, day=START, money="1000", k="20", held=None):
        self.tag, self.start, self.date, self.held, self.tape = tag, day, day, held, []
        self.twin = sr.Ledger(PACK, tag, fp.raw(money), game_day(day), day.year)
        self.twin.k = self.market_k = fp.raw(k)
        self.twin.trade_held = held or 0
        self.others, self.done, self.met = {}, set(), set()
        self.refresh()

    # --- the world ------------------------------------------------------------------------------------------------
    def now(self, day):
        self.tape.append(("now", day))
        self.date, self.twin.now = day, game_day(day)
        self.refresh()

    def refresh(self):
        """What the venues charge the fund today, and the lots their caps leave it."""
        fund = self.twin.fund
        for slot in fund.slots if fund else ():
            key = KEY_OF[slot]
            for buying in (True, False):
                fund.rates[slot, buying] = er.fee_rate(sr.market(), key, game_day(self.date), buying)
            cap = er.float_lots(sr.market(), key)
            fund.room[slot] = None if cap is None else cap - self.others.get(slot, 0)

    def scale(self, k):
        self.tape.append(("scale", k))
        self.twin.k = k

    def money(self, amount, held=0):
        self.tape.append(("money", amount, held))
        self.twin.money, self.twin.trade_held = amount, held if self.held is None else self.held

    def economy(self, gdp, income):
        self.tape.append(("economy", gdp, income))
        if self.twin.fund:
            self.twin.fund.gdp, self.twin.fund.income = gdp, income

    def price(self, slot, quote, level, queued=ONE):
        """The quote and the record's level of a listing, and the lasting change that waits for Monday."""
        self.tape.append(("price", slot, quote, level, queued))
        self.twin.quotes[slot], self.twin.levels[slot] = quote, level
        self.twin.queued[slot], self.twin.passing[slot] = queued, 0

    def warn(self, *ideas):
        self.tape.append(("warn", *ideas))
        self.twin.ideas = set(ideas)

    def default(self, on):
        self.tape.append(("default", on))
        self.twin.fund.in_default = on

    def others_hold(self, slot, lots):
        self.tape.append(("others_hold", slot, lots))
        self.others[slot] = lots
        self.refresh()

    def shut(self, slot, closed=True):
        """The exchange of a basket is closed: nothing is bought or sold there."""
        self.tape.append(("shut", slot, closed))
        (self.twin.fund.shut.add if closed else self.twin.fund.shut.discard)(slot)

    def cash(self, amount):
        """The fund's cash, as if earlier years had left it so."""
        self.tape.append(("cash", amount))
        self.twin.fund.book.cash = amount

    # --- the steps ------------------------------------------------------------------------------------------------
    def do(self, key):
        self.tape.append(("do", key))
        step = PACK.step[key]
        done = self.twin.do(step, self.date.year)
        if done:
            self.done.add(step.action)
        return done

    def day(self, ai=False):
        self.tape.append(("day", ai))
        self.twin.day(self.date.year, ai)

    def settle(self, year):
        self.tape.append(("settle", year))
        self.twin.settle(year)

    def week(self, week, k):
        self.tape.append(("week", week, k))
        self.market_k = k
        if self.twin.fund:
            self.twin.fund.week(week, k)

    def note_what_was_met(self):
        twin = self.twin
        self.met |= {(entry.kind, twin.state[entry.slot] // ONE) for entry in twin.entries}
        self.met |= {("note", code // ONE // 20 * 20) for code in twin.notes if code >= 100 * ONE}
        self.met |= {"unpaid"} if any(twin.unpaid) else set()
        self.met |= {"owed"} if twin.owed else set()


def figures(play, fresh=True):
    """(line, what the script keeps, the reference's value) of everything a ledger holds, shows or gives. What the
    script keeps is a variable, or a condition that counts 1 or 0. A value of None is not compared: the printed sums
    of the fund are refreshed by some moves only (fresh), and the tree's level is known in the game alone."""
    t, tag, rows = play.twin, play.tag, []
    entries = t.entries
    for name in bs.ENTRY_ARRAYS:
        rows += [("entries", f"cwic_st_{name}^{e.slot}", getattr(t, name)[e.slot]) for e in entries]
    for name in bs.SALE_ARRAYS:
        rows += [("sales", f"cwic_st_{name}^{s.id}", getattr(t, name)[s.id]) for e in entries for s in e.tranches]
    for name in bs.NOTE_ARRAYS:
        rows += [("journal", f"cwic_st_{name}^{n}", getattr(t, name)[n]) for n in range(sr.NOTES)]
    rows += [("sums", name, value) for name, value in (
        ("cwic_st_paid", t.paid), ("cwic_st_received", t.received), ("cwic_st_c_paid", t.c_paid), ("cwic_st_c_received", t.c_received),
        ("cwic_st_y_year", t.y_year), ("cwic_st_y_paid", t.y_paid), ("cwic_st_y_received", t.y_received), ("currentMoney", t.money),
        ("cwic_vc_carry", t.carry), ("cwic_fin_owed", t.owed), ("cwic_st_in_force", t.in_force() * ONE), ("cwic_st_giving", len(t.giving()) * ONE))]
    for name, value in (("swing", t.swing), ("fee_buy", t.fee_buy), ("fee_sell", t.fee_sell)):
        rows += [("rules", f"has_variable = cwic_st_{name}", (value is not None) * ONE), ("rules", "cwic_st_" + name, value or 0)]
    rows += [("rules", "global.cwic_st_" + name, getattr(t, name)) for name in {"USA": ("margin", "board"), "ENG": ("duty", "law")}.get(tag, ())]
    rows += [("rules", "cwic_st_duty_factor", t.duty_factor)] if tag == "ENG" else []
    rows += [("effects", "cwic_st_mod_" + token, value) for token, value in t.effects().items()]
    rows += [("effects", f"has_dynamic_modifier = {{ modifier = {bs.MODIFIER} }}", bool(t.giving()) * ONE)]
    rows += [("effects", f"has_idea = {idea}", (idea in t.ideas) * ONE) for idea in WARNINGS]
    for slot in LOOKED_AT:
        if HOST[slot] == tag:
            rows += [("shocks", f"global.cwic_stock_next_add^{slot}", t.passing.get(slot, 0)),
                     ("shocks", f"global.cwic_stock_next_mult^{slot}", t.queued.get(slot, ONE))]
    rows += [("shocks", TIMER, t.timer)] if tag == "USA" else []
    for e in entries:
        state, unpaid = t.state[e.slot] // ONE, t.unpaid[e.slot]
        icon = 4 if state == sr.HELD and unpaid else {sr.NONE: 1, sr.HELD: 2, sr.ENDED: 6, sr.REFUSED: 5, sr.CALLED: 4}[state]
        rows += [("shown", f"cwic_st_ui_{name}_{e.slot}", getattr(t, name)[e.slot]) for name in bs.ui_names(e)]
        rows += [("shown", f"cwic_st_ui_icon_{e.slot}", icon * ONE)]
        rows += [("shown", f"cwic_st_ui_pips_{e.slot}", t.sold[e.slot] + ONE)] if bs.pips(e) else []
    if t.fund:
        fund, book = t.fund, t.fund.book
        rows += [("fund", name, value) for name, value in (
            ("has_country_flag = cwic_st_has_fund", fund.set_up * ONE), ("cwic_st_fund_cash", book.cash), ("cwic_stock_cost_total", book.cost_total),
            ("cwic_stock_realised", book.realised), ("cwic_stock_fees_paid", book.fees), ("cwic_st_fund_interest", fund.interest),
            ("cwic_st_fund_draw", fund.drawing * ONE), ("cwic_st_fund_fill", fund.filling * ONE),
            ("has_variable = cwic_st_fund_dealt_week", (fund.dealt_week is not None) * ONE), ("cwic_st_fund_dealt_week", (fund.dealt_week or 0) * ONE),
            *((f"cwic_stock_lots^{slot}", book.lots[slot] * ONE) for slot in fund.slots))]
        cash, shares, interest = (fp.divide(value, t.k) for value in (book.cash, fund.value(play.market_k), fund.interest))
        rows += [("printed", "cwic_st_ui_" + name, value if fresh and fund.set_up else None)
                 for name, value in (("cash", cash), ("shares", shares), ("fund", cash + shares), ("interest", interest))]
    return rows


# --- the courses ----------------------------------------------------------------------------------------------------
def a_day_of(rng, year):
    return dt.date(year, 1, 1) + dt.timedelta(rng.randrange(365))


def course(tag, seed, make=Play, stops=3, years=None, look=None):
    """A campaign of its own for one ledger: steps in any order, prices that stray from the record, treasuries that run
    dry. Returns the play, stopped at its first difference. look, if given, sees the play at every stop."""
    rng = random.Random(f"{tag} {seed}")
    start = START if seed % 3 else a_day_of(rng, rng.randrange(1955, 1990))
    play = make(tag, start)
    steps = PACK.steps_of(tag)
    week = 220
    # The fund's rules do not hang on the calendar, and its weeks are the slow part: a dozen years are enough.
    for year in range(start.year, min(1997, start.year + (years or (12 if tag == "KUW" else 60)))):
        days = sorted(day for day in (a_day_of(rng, year) for _ in range(stops)) if day > start)
        for day in [dt.date(year, 1, 1)] * (year > start.year) + days:
            play.now(day)
            play.scale(fp.raw(f"{rng.uniform(4, 25):.5f}"))
            play.money(fp.raw(f"{rng.choice((rng.uniform(-2, 0.4), rng.uniform(0, 30), rng.uniform(100, 3000))):.5f}"),
                       held=fp.raw(f"{rng.uniform(0, 12):.5f}") if rng.random() < 0.3 else 0)
            play.economy(fp.raw(f"{rng.choice((0, rng.uniform(1, 40), rng.uniform(40, 900))):.5f}"), fp.raw(f"{rng.uniform(0, 3):.5f}"))
            for slot in LOOKED_AT:
                level = fp.raw(f"{rng.uniform(40, 900):.5f}")
                away = rng.choice((1, rng.uniform(0.02, 0.6), rng.uniform(0.5, 1.6), rng.uniform(3, 8)))
                play.price(slot, 0 if rng.random() < 0.08 else fp.multiply(level, fp.raw(f"{away:.5f}")), 0 if rng.random() < 0.02 else level,
                           fp.raw(f"{rng.uniform(0.5, 1.5):.5f}") if rng.random() < 0.2 else ONE)
            play.warn(*rng.choice(((), (), WARNINGS[:1], WARNINGS[1:], WARNINGS)))
            if day.month == 1 and day.day == 1:
                play.settle(year - 1)
            play.day(ai=rng.random() < 0.12)
            for _ in range(rng.randrange(3)):
                # Mostly a step that is open that day, now and then one the ledger is ready for, now and then any.
                luck, able = rng.random(), [step for step in steps if play.twin.may(step)]
                due = [step for step in able if step.start <= day and (step.closes is None or day <= step.closes)]
                choice = due if luck < 0.8 else able if luck < 0.9 else steps
                if choice:
                    play.do(rng.choice(choice).key)
            if tag == "KUW":
                play.default(rng.random() < 0.05)
                for slot in play.twin.fund.slots:
                    cap = er.float_lots(sr.market(), KEY_OF[slot])
                    if cap is not None and rng.random() < 0.3:
                        play.others_hold(slot, cap - rng.choice((0, rng.randrange(40), cap)))
                    play.shut(slot, rng.random() < 0.08)
                if play.twin.fund.set_up and rng.random() < 0.15:
                    play.cash(fp.raw(f"{rng.choice((0, rng.uniform(0, 300), rng.uniform(0, 9000))):.5f}"))
                for _ in range(rng.randrange(1, 4)):
                    week += rng.choice((1, 3, 13 - week % 13))
                    play.week(week, 0 if rng.random() < 0.03 else fp.raw(f"{rng.uniform(4, 25):.5f}"))
            play.note_what_was_met()
            if look:
                look(play)
            if play.difference:
                return play
    return play


def on_the_record(tag, make=Play):
    """The record's own course: its steps on their days, prices that never leave it, a settlement every January. The
    fund deals in the first and the third quarter."""
    play = make(tag, START)
    fund = play.twin.fund
    if fund:
        play.economy(fp.raw("28"), fp.raw("0.9"))
    days = {step.record for step in PACK.record_steps(tag)} | {last + dt.timedelta(1) for _, last in PACK.closing(tag)}
    days |= {dt.date(year, month, 1) for year in range(1950, sr.LAST_YEAR + 1) for month in ((1, 7) if fund else (1,))}
    for day in sorted(day for day in days if day > START):
        play.now(day)
        levels = {**sr.at_record(PACK, day), **({slot: sr.record_level(KEY_OF[slot], day) for slot in fund.slots} if fund else {})}
        for slot, level in levels.items():
            play.price(slot, level, level)
        if (day.month, day.day) == (1, 1):
            play.settle(day.year - 1)
        play.day(ai=True)
        if fund and day.day == 1:
            play.week(week_of(day) // 13 * 13, fp.raw("20"))
        play.note_what_was_met()
        if play.difference:
            break
    return play


def worthless_warrants(make=Play):
    """A guarantee whose warrants are sold with the share under their price."""
    play = make("USA", dt.date(1980, 6, 2))
    play.do("take_chrysler")
    level = PACK.by_key["chrysler"].tranches[0].level
    play.price(PACK.by_key["chrysler"].share, fp.multiply(level, fp.raw("0.3")), level)
    play.do("sell_chrysler_warrants")
    return play


def guaranteed(make=Play, share="1"):
    """The Treasury has guaranteed Chrysler, whose share stands at this part of the record's level at the year's end."""
    play = make("USA", dt.date(1980, 6, 2))
    play.do("take_chrysler")
    level = fp.raw("8")
    play.price(PACK.by_key["chrysler"].share, fp.multiply(level, fp.raw(share)), level)
    play.settle(1980)
    return play


def a_guarantee_called(make=Play):
    return guaranteed(make, "0.45")


def a_share_not_quoted(make=Play):
    return guaranteed(make, "0")


def a_year_for_the_fund(make=Play):
    """Kuwait's treasury holds a hundred, of which sixty wait for trade bills: the fund gets half of the rest."""
    play = make("KUW", dt.date(1961, 1, 2))
    play.money(fp.raw("100"), fp.raw("60"))
    play.economy(fp.raw("5000"), fp.raw("400"))
    play.settle(1960)
    return play


def held_back(make=Play, cash="1000", gdp="300"):
    """A fund that wants half its value in New York and cannot sell what it holds in London and Tokyo."""
    play = make("KUW", dt.date(1980, 1, 1))
    play.economy(fp.raw("300"), 0)
    for slot in play.twin.fund.slots:
        play.price(slot, fp.raw("200"), fp.raw("200"))
    play.week(12, fp.raw("12"))
    play.do("fund_wide")
    play.week(13, fp.raw("12"))
    london, _, tokyo = play.twin.fund.slots
    play.shut(london)
    play.shut(tokyo)
    play.cash(fp.raw(cash))
    play.economy(fp.raw(gdp), 0)
    play.do("fund_newyork")
    play.week(26, fp.raw("12"))
    return play


def with_little_cash(make=Play):
    return held_back(make)


def with_little_room(make=Play):
    """The country's product has shrunk, and with it the cap on what the fund may hold."""
    return held_back(make, cash="13500", gdp="180")


def left_alone(tag, make=Play):
    """Nobody takes a step: what can lapse lapses, and no money moves but what the entries held from the start bring."""
    play = make(tag, dt.date(1960, 1, 1))
    for year in range(1961, 1996):
        for day in (dt.date(year, 1, 1), dt.date(year, 7, 1)):
            play.now(day)
            if day.month == 1:
                play.settle(year - 1)
            play.day()
    return play


def london_left_alone(make=Play):
    return left_alone("ENG", make)


def newyork_left_alone(make=Play):
    return left_alone("USA", make)


def a_lean_treasury(make=Play):
    """British Leyland in a year the treasury can pay and in one it cannot."""
    play = make("ENG", dt.date(1975, 8, 12))
    play.now(dt.date(1976, 1, 1))
    play.settle(1975)
    play.now(dt.date(1978, 1, 1))
    play.money(fp.raw("3"))
    play.settle(1977)
    return play


# The rare cases, by ledger, and what the game plays: the record, two courses of chance and every rare case.
SCENES = {"USA": (worthless_warrants, a_guarantee_called, a_share_not_quoted, newyork_left_alone),
          "KUW": (a_year_for_the_fund, with_little_cash, with_little_room),
          "ENG": (a_lean_treasury, london_left_alone)}


@lru_cache(maxsize=None)
def courses(tag):
    """{name: the course} for one ledger, as the game plays them, one after another."""
    found = {"the_record": on_the_record(tag)}
    for seed in (1, 2):
        found[f"chance_{seed}"] = course(tag, seed, stops=2, years=8 if tag == "KUW" else 48)
    found.update((scene.__name__, scene()) for scene in SCENES[tag])
    return found


def replay(play, held):
    """The same moves on a fresh ledger, with the cash the game itself holds back: (move, the play, fresh) after each
    move that the fixture logs."""
    again = Play(play.tag, play.start, held=held)
    yield "begin", again, False
    for name, *args in play.tape:
        done = getattr(again, name)(*args)
        if name in LOGGED:
            yield name, again, name in ("settle", "week") or bool(done)


# --- the moves as numbers, and the script that plays them -----------------------------------------------------------
def numbers(name, *args):
    """A move as the tape carries it: its place in MOVES and four numbers, all as counts."""
    if name in ("begin", "now"):
        cells = [game_day(args[0]) * ONE, args[0].year * ONE]
    elif name == "money":
        cells = args[:1]                                # what is held of it is the game's own business
    elif name == "price":
        cells = [args[0] * ONE, *args[1:]]
    elif name == "warn":
        cells = [(idea in args) * ONE for idea in WARNINGS]
    elif name == "others_hold":
        cells = [args[0] * ONE, args[1] * ONE]
    elif name == "shut":
        cells = [HOSTS.index(HOST[args[0]]) * ONE, args[1] * ONE]
    elif name == "do":
        cells = [PACK.step[args[0]].id * ONE]
    elif name == "week":
        cells = [args[0] * ONE, args[1]]
    elif name in ("default", "day", "settle"):
        cells = [args[0] * ONE]
    else:
        cells = args
    return [MOVES.index(name) * ONE, *cells, *[0] * (4 - len(cells))]


def tape(play):
    return [number for move in (("begin", play.start), *play.tape) for number in numbers(*move)]


A, B, C, D = (f"cwic_stfx_{letter}" for letter in "abcd")


def put(name, value):
    return f"set_variable = {{ {name} = {value} }}"


def if_is(name, value, *lines):
    return f"if = {{ limit = {{ check_variable = {{ {name} = {value} }} }} " + " ".join(lines) + " }"


def quoted(slot, quote, level, queued):
    return [put(f"global.cwic_stock_{name}^{slot}", value) for name, value in (("quote", quote), ("level", level), ("next_mult", queued), ("next_add", 0))]


def move_lines(name):
    """What a move does in the script. Its four numbers stand in the temps A to D."""
    today = [put("global.cwic_stock_day", A), put("global.cwic_stfx_year", B)]
    return {
        "begin": ["cwic_stfx_empty = yes", *today, "cwic_stfx_open = yes"],
        "now": today,
        "scale": [put("global.cwic_st_k", A)],
        "money": [put("currentMoney", A)],
        "economy": [put("grossdomesticproduct", A), put("display_income", B)],
        "price": quoted(A, B, C, D),
        "warn": ["cwic_stfx_calm = yes", *(if_is(cell, 1, f"add_ideas = {idea}") for cell, idea in zip((A, B), WARNINGS))],
        "default": [if_is(A, 1, "set_country_flag = CWIC_DEFAULTED"), if_is(A, 0, "clr_country_flag = CWIC_DEFAULTED")],
        "others_hold": [f"set_variable = {{ global.cwic_stock_lots_out^{A} = {{ value = cwic_stock_lots^{A} add = {B} }} }}"],
        "shut": [if_is(A, n, if_is(B, on, f"{host} = {{ {word}_country_flag = cwic_stock_exchange_closed }}"))
                 for n, host in enumerate(HOSTS) for on, word in ((1, "set"), (0, "clr"))],
        "cash": [put("cwic_st_fund_cash", A)],
        "do": [f"set_temp_variable = {{ cwic_st_step = {A} }}", "set_temp_variable = { cwic_st_year = global.cwic_stfx_year }",
               "set_temp_variable = { cwic_st_silent = 0 }", "cwic_st_do = yes"],
        "day": [put("global.cwic_stfx_ai", A), "cwic_stfx_day = yes"],
        "settle": [f"set_temp_variable = {{ cwic_st_year = {A} }}", "cwic_st_settle_year = yes"],
        # The market's weekly step calls the managers of a country that keeps a fund, and of no other.
        "week": [put("global.cwic_stock_week", A), put("global.cwic_stock_k", B), "if = { limit = { has_country_flag = cwic_st_has_fund } cwic_st_fund_week = yes }"],
    }[name]


PAGE = 900              # moves to a page: a loop of the game ends after 1,001 turns whatever its end


def player(tag, tapes):
    """The loop that plays global.cwic_stfx_tape on one ledger: only the moves its courses make."""
    used = {MOVES[number // ONE] for numbers in tapes for number in numbers[::5]}
    pages = -(-max(map(len, tapes)) // (5 * PAGE))
    out = ["set_temp_variable = { cwic_stfx_at = 0 }", "for_loop_effect = {", f"\tend = {pages}", "\tvalue = cwic_stfx_page",
           "\tfor_loop_effect = {", f"\t\tend = {PAGE}", "\t\tvalue = cwic_stfx_turn", "\t\tif = {",
           "\t\t\tlimit = { check_variable = { cwic_stfx_at < global.cwic_stfx_tape^num } }"]
    for cell in ("cwic_stfx_move", A, B, C, D):
        out += [f"\t\t\tset_temp_variable = {{ {cell} = global.cwic_stfx_tape^cwic_stfx_at }}", "\t\t\tadd_to_temp_variable = { cwic_stfx_at = 1 }"]
    out += ["\t\t\tset_temp_variable = { cwic_stfx_tell = 0 }"]
    word = "if"
    for number, name in enumerate(MOVES):
        if name in used:
            lines = move_lines(name) + (["set_temp_variable = { cwic_stfx_tell = 1 }"] if name in LOGGED else [])
            out += [f"\t\t\t{word} = {{ # {name}", f"\t\t\t\tlimit = {{ check_variable = {{ cwic_stfx_move = {number} }} }}", *("\t\t\t\t" + line for line in lines), "\t\t\t}"]
            word = "else_if"
    return [*out, "\t\t\t" + if_is("cwic_stfx_tell", 1, f"cwic_stfx_log_{tag} = yes"), "\t\t}", "\t}", "}"]


@lru_cache(maxsize=None)
def tapes_of(tag):
    return {name: tape(play) for name, play in courses(tag).items()}


def script(tag, name, numbers):
    return [f'log = "CWIC_STFX;begin;{tag};{name}"', "clear_array = global.cwic_stfx_tape",
            *(f"add_to_array = {{ global.cwic_stfx_tape = {bs.num(number)} }}" for number in numbers),
            f"cwic_stfx_play_{tag} = yes", f'log = "CWIC_STFX;end;{tag};{name}"']


def in_a_course(engine, name, new):
    """A step of the engine as shipped, that takes the course's year and the course's word on who plays."""
    body = re.search(rf"^{name} = \{{\n(.*?)^\}}", engine, re.M | re.S)[1]
    assert "global.year" in body, name
    return f"{new} = {{\n" + body.replace("global.year", "global.cwic_stfx_year").replace("is_ai = yes", "check_variable = { global.cwic_stfx_ai = 1 }") + "}\n"


def lines_of(tag, name="CWIC_STFX;ledger"):
    """The script that logs a ledger: every figure is copied to a global, because a log line prints globals only."""
    groups, play = {}, Play(tag)
    for line, expression, _ in figures(play):
        groups.setdefault(line, []).append(expression)
    out = ["cwic_stock_init_portfolio = yes"] if play.twin.fund else []      # before the fund is founded there is no book to read
    for line, expressions in groups.items():
        for part in range(0, len(expressions), 20):
            piece = expressions[part:part + 20]
            for n, expression in enumerate(piece):
                if " = " in expression:
                    out += [f"set_variable = {{ global.cwic_stfx_{n} = 0 }}", f"if = {{ limit = {{ {expression} }} set_variable = {{ global.cwic_stfx_{n} = 1 }} }}"]
                else:
                    out.append(f"set_variable = {{ global.cwic_stfx_{n} = {expression} }}")
            out.append(f'log = "{name};{line};' + ";".join(f"[?global.cwic_stfx_{n}|5]" for n in range(len(piece))) + '"')
    return out


def ladder():
    """Where the British tree's ladder stands -> cwic_stfx_level (-1: on no step of it)."""
    return ["set_variable = { cwic_stfx_level = -1 }",
            *(f"if = {{ limit = {{ has_idea = {idea} }} set_variable = {{ cwic_stfx_level = {n} }} }}" for n, idea in enumerate(LEVELS))]


KEPT = ("currentMoney", "grossdomesticproduct", "display_income", "cwic_vc_carry", "cwic_fin_owed")
MARKET = ("global.cwic_stock_day", "global.cwic_stock_week", "global.cwic_stock_k", "global.cwic_st_k", TIMER,
          *(f"global.cwic_stock_{name}^{slot}" for slot in LOOKED_AT for name in ("quote", "level", "lots_out")))
QUEUES = ("next_add", "next_mult")                              # a shock reaches every listing of a host: both are kept whole
ZEROED = ("paid", "received", "c_paid", "c_received", "y_year", "y_paid", "y_received", "duty_factor", "fund_cash", "fund_interest", "fund_draw", "fund_fill")


def effects():
    engine = (bs.MOD / "common" / "scripted_effects" / "CWIC_State_Market.txt").read_text(encoding="utf-8")
    tags = DATA["ledgers"]
    out = ["# Generated by _tools/stock_market/fixture_state.py. A test fixture: not part of the mod.", "",
           "# Two steps of the engine, with the course's year and the course's word on who plays.",
           in_a_course(engine, "cwic_st_open", "cwic_stfx_open"), in_a_course(engine, "cwic_st_day", "cwic_stfx_day")]

    def effect(name, lines, note=None):
        out.extend([f"# {note}"] if note else [])
        out.extend([f"{name} = {{", *("\t" + line for line in lines), "}", ""])
    effect("cwic_stfx_calm", [f"if = {{ limit = {{ has_idea = {idea} }} remove_ideas = {idea} }}" for idea in WARNINGS], "No warning of the market on the country.")
    effect("cwic_stfx_empty", [
        *(f"clear_array = cwic_st_{name}" for name in (*bs.ENTRY_ARRAYS, *bs.SALE_ARRAYS, *bs.NOTE_ARRAYS)),
        *(f"set_variable = {{ cwic_st_{name} = 0 }}" for name in ZEROED),
        *(f"if = {{ limit = {{ has_variable = cwic_st_{name} }} clear_variable = cwic_st_{name} }}" for name in ("swing", "fee_buy", "fee_sell", "fund_dealt_week")),
        "clr_country_flag = cwic_st_has_fund", "clr_country_flag = CWIC_DEFAULTED", "cwic_stfx_calm = yes",
        "if = {", "\tlimit = { OR = { " + " ".join(f"original_tag = {tag}" for tag in tags if Play(tag).twin.fund) + " } }", "\tcwic_stock_init_portfolio = yes",
        "\tfor_loop_effect = {", "\t\tend = cwic_stock_lots^num", "\t\tvalue = i", "\t\tset_variable = { cwic_stock_lots^i = 0 }", "\t\tset_variable = { cwic_stock_cost^i = 0 }", "\t}",
        *("\t" + put(name, 0) for name in ("cwic_stock_cost_total", "cwic_stock_realised", "cwic_stock_fees_paid")), "}",
        *(put(name, 0) for name in (TIMER, *KEPT[1:])), put("currentMoney", 1000), put("global.cwic_st_k", 20), put("global.cwic_stock_k", 20),
        *(line for slot in LOOKED_AT for line in (*quoted(slot, 0, 0, 1), put(f"global.cwic_stock_lots_out^{slot}", 0))),
        *(f"{tag} = {{ clr_country_flag = cwic_stock_exchange_closed }}" for tag in HOSTS),
        "cwic_st_sync = yes",
    ], "An empty ledger, an empty fund and a market without quotes: where every course begins.")
    for tag in tags:
        effect(f"cwic_stfx_log_{tag}", lines_of(tag), f"Everything the ledger of {tag} holds.")
        effect(f"cwic_stfx_where_{tag}", [
            "cwic_fin_free_cash = yes", "set_variable = { global.cwic_stfx_0 = global.cwic_stock_day }", "set_variable = { global.cwic_stfx_1 = global.year }",
            "set_variable = { global.cwic_stfx_2 = global.cwic_st_k }", "set_variable = { global.cwic_stfx_3 = global.cwic_stock_k }", "set_variable = { global.cwic_stfx_4 = currentMoney }",
            "set_variable = { global.cwic_stfx_5 = cwic_trq_held }", "set_variable = { global.cwic_stfx_6 = grossdomesticproduct }",
            "set_variable = { global.cwic_stfx_7 = 0 }", "if = { limit = { is_ai = yes } set_variable = { global.cwic_stfx_7 = 1 } }",
            "set_variable = { global.cwic_stfx_8 = display_income }",
            f'log = "CWIC_STFX;where;{tag};' + ";".join(f"[?global.cwic_stfx_{n}|5]" for n in range(9)) + '"', f"cwic_stfx_log_{tag} = yes"],
            "The day, the scales, the treasury and what is held of it, who plays, and the ledger.")
        tapes = tapes_of(tag)
        effect(f"cwic_stfx_play_{tag}", player(tag, list(tapes.values())), f"Play the course that stands in global.cwic_stfx_tape on the ledger of {tag}.")
        body = [line for name, numbers in tapes.items() for line in script(tag, name, numbers)]
        if tag == "ENG":
            # What refusing costs outside the ledger, and where the tree's own ladder stands before and after. The game
            # reckons a country's stability from what the effect changes and more, so the cost is measured against the
            # same effect done by hand, well above the floor.
            step = PACK.step["refuse_leyland"]
            cost = PACK.design["let_go"]["leyland"]["stability"]
            body = [*ladder(), put("global.cwic_stfx_ladder", "cwic_stfx_level"), *body, 'log = "CWIC_STFX;begin;ENG;stability"', "cwic_stfx_empty = yes",
                    put("global.cwic_stock_day", game_day(step.start)), put("global.cwic_stfx_year", step.start.year), "cwic_stfx_open = yes",
                    "add_stability = 0.2", put("global.cwic_stfx_0", "stability"), f"add_stability = {cost}", put("global.cwic_stfx_1", "stability"),
                    f"set_temp_variable = {{ {A} = {step.id} }}", *move_lines("do"), put("global.cwic_stfx_2", "stability"), *ladder(),
                    put("global.cwic_stfx_3", "global.cwic_stfx_ladder"), put("global.cwic_stfx_4", "cwic_stfx_level"),
                    'log = "CWIC_STFX;outside;' + ";".join(f"[?global.cwic_stfx_{n}|{5 if n < 3 else 0}]" for n in range(5)) + '"',
                    'log = "CWIC_STFX;end;ENG;stability"', "add_stability = -0.2",
                    *(f"if = {{ limit = {{ has_idea = {idea} }} remove_ideas = {idea} }}" for idea in LEVELS),
                    *(if_is("global.cwic_stfx_ladder", n, f"add_ideas = {idea}") for n, idea in enumerate(LEVELS)), "clear_variable = cwic_stfx_level"]
        effect(f"cwic_stfx_courses_{tag}", [
            *(put(f"global.cwic_stfx_kept_{n}", name) for n, name in enumerate(KEPT)), *body, "clear_array = global.cwic_stfx_tape",
            "cwic_stfx_empty = yes", "clr_country_flag = cwic_st_has_ledger",
            *(put(name, f"global.cwic_stfx_kept_{n}") for n, name in enumerate(KEPT))], f"The courses of {tag}: " + ", ".join(tapes) + ".")
    everyone = [f"{tag} = {{ if = {{ limit = {{ has_country_flag = {bs.FLAG} }} %s_{tag} = yes }} }}" for tag in tags]
    effect("cwic_stfx_where", [line % "cwic_stfx_where" for line in everyone])
    effect("cwic_stfx_first", [
        'log = "CWIC_STFX;begin;all;seat"', "cwic_stfx_where = yes", 'log = "CWIC_STFX;end;all;seat"',
        *(put(f"global.cwic_stfx_market_{n}", name) for n, name in enumerate(MARKET)),
        *(line for name in QUEUES for line in (f"clear_array = global.cwic_stfx_{name}", "for_loop_effect = {", f"\tend = global.cwic_stock_{name}^num", "\tvalue = i",
                                               f"\tset_temp_variable = {{ cwic_stfx_cell = global.cwic_stock_{name}^i }}",
                                               f"\tadd_to_array = {{ global.cwic_stfx_{name} = cwic_stfx_cell }}", "}")),
        *(line % "cwic_stfx_courses" for line in everyone),
        *(put(name, f"global.cwic_stfx_market_{n}") for n, name in enumerate(MARKET)),
        *(line for name in QUEUES for line in ("for_loop_effect = {", f"\tend = global.cwic_stfx_{name}^num", "\tvalue = i",
                                               f"\tset_variable = {{ global.cwic_stock_{name}^i = global.cwic_stfx_{name}^i }}", "}")),
        'log = "CWIC_STFX;played"'],
        "Day 1: the ledgers as the pulse has opened them, then the courses, then the market as it was.")
    effect("cwic_stfx_second", [
        'log = "CWIC_STFX;begin;all;after"', "cwic_stfx_where = yes", 'log = "CWIC_STFX;end;all;after"',
        "set_variable = { global.cwic_st_settled = { value = global.year subtract = 1 } }", 'log = "CWIC_STFX;begin;all;settled"'],
        "Day 2: the ledgers as the pulse has opened them again. The stored year goes one back.")
    effect("cwic_stfx_third", ["cwic_stfx_where = yes", 'log = "CWIC_STFX;end;all;settled"', f'log = "{MARKER}"'], "Day 3: the year before, settled by the pulse.")
    effect("cwic_stfx_next", [
        "if = { limit = { NOT = { check_variable = { global.cwic_stfx_look > 0 } } } set_variable = { global.cwic_stfx_look = global.year } }",
        "set_temp_variable = { cwic_st_year = global.cwic_stfx_look }", "cwic_st_settle_year = yes", "add_to_variable = { global.cwic_stfx_look = 1 }"],
        "For a person who looks: the settlement of the next year in turn.")
    return "\n".join(out)


MARKER = "CWIC_STFX;complete"
DESCRIPTOR = 'name="CWIC State and Market Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'


def on_actions():
    """The fixture's days: each stage runs once, late in a day whose pulse has run, and never two in a day."""
    out = ["# Generated by _tools/stock_market/fixture_state.py. A test fixture: not part of the mod.", "on_actions = {", "\ton_daily = {", "\t\teffect = {"]
    for stage, name in ((3, "third"), (2, "second"), (1, "first")):
        before = f"check_variable = {{ global.cwic_stfx_stage = {stage - 1} }}" if stage > 1 else "NOT = { check_variable = { global.cwic_stfx_stage > 0 } }"
        out += ["\t\t\tif = {", "\t\t\t\tlimit = {", "\t\t\t\t\ttag = USA", f"\t\t\t\t\thas_country_flag = {bs.FLAG}", "\t\t\t\t\tcheck_variable = { global.cwic_st_k > 0 }",
                f"\t\t\t\t\t{before}", "\t\t\t\t\tcheck_variable = { global.cwic_st_last_day = global.cwic_stock_day }",
                "\t\t\t\t\tNOT = { check_variable = { global.cwic_stfx_seen = global.cwic_stock_day } }", "\t\t\t\t}",
                f"\t\t\t\tset_variable = {{ global.cwic_stfx_stage = {stage} }}", "\t\t\t\tset_variable = { global.cwic_stfx_seen = global.cwic_stock_day }",
                f"\t\t\t\tcwic_stfx_{name} = yes", "\t\t\t}"]
    return "\n".join([*out, "\t\t}", "\t}", "}", ""])


def render(dates=False):
    pressed = ["# Generated by _tools/stock_market/fixture_state.py. A test fixture: not part of the mod."]
    words = ["l_english:"]
    for tag in DATA["ledgers"]:
        name = f"CWIC_stfx_next_{tag}"
        pressed += [f"{bs.category(tag)} = {{", f"\t{name} = {{", "\t\ticon = generic_economy", f"\t\tallowed = {{ original_tag = {tag} }}",
                    "\t\tvisible = { check_variable = { global.cwic_stfx_stage > 2 } }", "\t\tai_will_do = { factor = 0 }", "\t\tcomplete_effect = {",
                    f"\t\t\tcustom_effect_tooltip = {name}_tt", "\t\t\thidden_effect = { cwic_stfx_next = yes }", "\t\t}", "\t}", "}", ""]
        words += [f' {name}:0 "TEST MOD: settle the next year"', f' {name}_desc:0 "Not part of the mod. Runs the yearly settlement for the next year in turn."',
                  f' {name}_tt:0 "The ledger is settled for one more year."']
    files = {"descriptor.mod": DESCRIPTOR, "common/scripted_effects/zz_cwic_state_fixture_effects.txt": effects(),
             "common/on_actions/zz_cwic_state_fixture_on_actions.txt": on_actions(), "common/decisions/zz_cwic_state_fixture_decisions.txt": "\n".join(pressed),
             "localisation/english/zz_cwic_state_fixture_l_english.yml": "\n".join([*words, ""])}
    if not dates:
        # The same file name as the mod's, so this copy takes its place.
        files["common/decisions/" + bs.DECISIONS.name] = bs.build_decisions(PACK, lift_dates=True)
    return files


# --- reading the log ----------------------------------------------------------------------------------------------
def read_log(lines):
    """{(tag, course): the fixture's and the engine's lines between its first and its last}."""
    parts, current = {None: []}, None
    for line in lines:
        match = re.search(r"(CWIC_ST(?:FX|ATE);.*)$", line)
        if match:
            fields = [field.strip() for field in match[1].split(";")]
            if fields[:2] == ["CWIC_STFX", "begin"]:
                current = tuple(fields[2:4])
                parts[current] = []
            elif fields[:2] == ["CWIC_STFX", "end"]:
                current = None
            else:
                parts[current].append(fields)
    return parts


def ledger_lines(play, fresh):
    """What cwic_stfx_log_<tag> logs of a play: (line, expressions, values)."""
    groups = {}
    for line, expression, value in figures(play, fresh):
        groups.setdefault(line, []).append((expression, value))
    return [(line, *zip(*cells[part:part + 20])) for line, cells in groups.items() for part in range(0, len(cells), 20)]


def same_line(fields, line):
    """Whether a line of the log is this line of the reference (state_reference.Ledger.lines)."""
    return fields[:2] == ["CWIC_STATE", line[0]] and [fp.raw(text) for text in fields[2:]] == line[1:]


def differs(fields, line, expressions, values):
    """The first figure of a logged line that is not the reference's, in words; None if all are."""
    if fields[:3] != ["CWIC_STFX", "ledger", line] or len(fields) != 3 + len(values):
        return f"{';'.join(fields[:4])} where the line {line} was due"
    return next((f"{expression}: the game has {text}, the reference {fp.show(value, 5)}" for expression, text, value in zip(expressions, fields[3:], values)
                 if value is not None and fp.raw(text) != value), None)


def compare(logged, moves):
    """(figures compared, the first difference) of one course."""
    logged, count, before = iter(logged), 0, 0
    for number, (move, play, fresh) in enumerate(moves):
        where = f"move {number} ({move} on {play.date})"
        for line in play.twin.lines[before:]:           # the engine's own lines come before the fixture's
            fields = next(logged, ["nothing"])
            if not same_line(fields, line):
                return count, f"{where}: {';'.join(fields)} where the reference has {line[0]} {[value / ONE for value in line[1:]]}"
            count += len(line) - 1
        before = len(play.twin.lines)
        for line, expressions, values in ledger_lines(play, fresh):
            wrong = differs(next(logged, ["nothing"]), line, expressions, values)
            if wrong:
                return count, f"{where}: {wrong}"
            count += sum(value is not None for value in values)
    rest = len(list(logged))
    return count, f"{rest} lines more than the reference" if rest else None


def seats(logged):
    """{tag: (the figures of its line "where", its lines, the engine's lines before them)}."""
    found, state = {}, []
    for fields in logged:
        if fields[0] == "CWIC_STATE":
            state.append(fields)
        elif fields[1] == "where":
            tag = fields[2]
            found[tag] = ([fp.raw(text) for text in fields[3:]], [], state)
        else:
            found[tag][1].append(fields)
    return found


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


def opened(where, tag):
    """The reference of a ledger that the pulse has opened on the day of a line "where", and has given its first day."""
    day, year, k, market_k, money, held, gdp, ai, income = where
    play = Play(tag, dt.date.fromordinal(day // ONE + 1), money=fp.show(money, 5), k=fp.show(k, 5), held=held)
    play.market_k = market_k
    play.economy(gdp, income)
    play.day(ai=bool(ai))
    return play


def check(parts):
    """Compare a log (read_log) with the reference: the report."""
    report, tags = Report(), DATA["ledgers"]
    report.add("the fixture ran to its end", any(fields[:2] == ["CWIC_STFX", "complete"] for fields in parts[None]))
    first, again, settled = (seats(parts.get(("all", name), [])) for name in ("seat", "after", "settled"))
    report.add("the pulse opened a ledger for each country of the pack", sorted(first) == sorted(tags), ", ".join(sorted(first)))
    for name, found in (("on the first day", first), ("a second time, after the courses", again)):
        for tag, (where, lines, _) in found.items():
            play = opened(where, tag)
            wrong = [differs(fields, *want) for fields, want in zip(lines, ledger_lines(play, False))]
            wrong = [text for text in wrong if text and "currentMoney" not in text]
            report.add(f"{tag} opened {name} stands as the record has it that day", lines and not wrong, wrong[0] if wrong else str(play.date))
    for tag in tags:
        held = first[tag][0][5] if tag in first else 0
        for name, play in courses(tag).items():
            logged = parts.get((tag, name))
            count, wrong = compare(logged, replay(play, held)) if logged else (0, "not in the log")
            report.add(f"{tag} {name}", logged and not wrong, wrong or f"{count} figures over {sum(move[0] in LOGGED for move in play.tape)} moves")
    outside = next((fields[2:] for fields in parts.get(("ENG", "stability"), []) if fields[1] == "outside"), None)
    if outside:
        start, by_hand, refused = map(fp.raw, outside[:3])
        report.add("ENG refusing British Leyland costs stability", by_hand < start and abs((refused - by_hand) - (by_hand - start)) <= 10,
                   f"{outside[1]} to {outside[2]}, and {outside[0]} to {outside[1]} by hand")
        steps = [event[1] for play in courses("ENG").values() for event in play.twin.events if event[0] == "tree"]
        level = int(outside[3])
        for step in steps if level >= 0 else ():
            level = min(level + 1, 6) if step == "ENG_privatise_economy" else max(level - 1, 0)
        report.add("ENG the tree's own ladder moved with every sale and purchase", level == int(outside[4]), f"from {outside[3]} to {outside[4]} by {len(steps)} steps")
    else:
        report.add("ENG what a step does outside the ledger", False, "not in the log")
    for tag, (where, lines, state) in settled.items():
        # The pulse settles before the fixture logs that day, with a treasury and a revenue no line has: the sums and
        # the fund's cash are not compared here. Every course compares them.
        play = opened(again[tag][0], tag)
        play.now(dt.date.fromordinal(where[0] // ONE + 1))
        year = where[1] // ONE - 1
        play.settle(year)
        play.day(ai=bool(where[7]))
        kept = [(fields, want) for fields, want in zip(lines, ledger_lines(play, False)) if want[0] not in ("sums", "fund", "printed", "shown")]
        wrong = [text for text in (differs(fields, *want) for fields, want in kept) if text]
        sums = dict(zip(*next(want[1:] for want in ledger_lines(play, False) if want[0] == "sums")))
        told = dict(zip(sums, next((fields[3:] for fields in lines if fields[2] == "sums"), [])))
        report.add(f"{tag} the pulse settled {year} on the third day", kept and not wrong and told.get("cwic_st_y_year") == f"{year}.00000", wrong[0] if wrong else
                   "paid {} and received {}; the reference, with the treasury of the evening before: {} and {}".format(
                       told.get("cwic_st_y_paid"), told.get("cwic_st_y_received"), fp.show(sums["cwic_st_y_paid"], 5), fp.show(sums["cwic_st_y_received"], 5)))
    settles = [line for line in parts.get(("all", "settled"), []) if line[:2] == ["CWIC_STATE", "settle"]]
    report.add("one settlement each, no more", len(settles) == len(settled) > 0, f"{len(settles)} lines")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("write", "check"))
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    parser.add_argument("--dates", action="store_true", help="keep the days of the decisions")
    args = parser.parse_args()
    if args.action == "check":
        return 0 if check(read_log(Path(args.path).read_text(encoding="utf-8", errors="replace").splitlines())).show() else 1
    for name, text in render(args.dates).items():
        target = Path(args.path) / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8-sig" if name.endswith(".yml") else "utf-8"))     # the game reads a text file by its mark only
    print(f"Test mod written to {args.path}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
