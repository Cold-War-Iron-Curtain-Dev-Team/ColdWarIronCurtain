"""Tests for The State and the Market: the pack, the generated files, and the script against its reference twin.

The script is not imitated here: StateCountry runs the game files themselves through the offline interpreter
(content_harness.Country), in the game's fixed-point arithmetic, and every value it leaves is compared with
state_reference.Ledger after every step. The courses are those of fixture_state.py, which the game plays too: they
take the steps of the three ledgers in any order, with prices, treasuries, warnings and seasons of their own, so that
every branch is met. Planted faults show that the comparison sees a wrong step. The test mod itself is run here as
well (GameFixture), so that a run of the game is not spent on a slip in it.
"""
import copy
import datetime as dt
import random
import re
import sys
import unittest
from functools import lru_cache, partial
from pathlib import Path

import build_state as bs
import content_harness as ch
import fixedpoint as fp
import fixture_state as fs
import state_reference as sr
from history_path import game_day

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gui_preview"))
from guirender import get, parse  # noqa: E402

ONE = fp.SCALE
MOD = bs.MOD
DATA, PACK, START, TIMER, LOOKED_AT = fs.DATA, fs.PACK, fs.START, fs.TIMER, fs.LOOKED_AT
ENGINE = MOD / "common" / "scripted_effects" / "CWIC_State_Market.txt"
TRIGGER_FILE = MOD / "common" / "scripted_triggers" / "CWIC_State_Market_Triggers.txt"
ON_ACTIONS = MOD / "common" / "on_actions" / "CWIC_State_Market_on_actions.txt"
HAND_WRITTEN = (ENGINE, TRIGGER_FILE, ON_ACTIONS)
VC_ENGINE = MOD / "common" / "scripted_effects" / "CWIC_Venture_Capital_Engine.txt"
TREE_FILE = MOD / "common" / "scripted_effects" / "ENG_scripted_effects.txt"
SHOCKS = ("cwic_stock_api_shock_host", "cwic_stock_api_shock_asset")
MARKS = re.compile("\u00a7.")              # the text files' colour marks
SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "add_stability", "add_timed_idea",
           "add_ideas", "remove_ideas", "swap_ideas", *sr.TREE, *SHOCKS)
CELLS = (*bs.ENTRY_ARRAYS, *bs.SALE_ARRAYS, *bs.NOTE_ARRAYS)


def as_blocks(text, where, only=None):
    body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
    assert body.count("{") == body.count("}"), where
    found = {}
    for key, _, value in parse(text):
        assert key not in found, key
        if only is None or key in only:
            found[key] = value
    return found


def read(path):
    return path.read_text(encoding="utf-8-sig")


TEXTS = {"engine": read(ENGINE), "tables": read(bs.TABLES)}
EFFECTS = {**as_blocks(TEXTS["engine"], ENGINE), **as_blocks(TEXTS["tables"], bs.TABLES),
           **as_blocks(read(VC_ENGINE), VC_ENGINE, only=("cwic_vc_credit_payout",)), **as_blocks(read(TREE_FILE), TREE_FILE, only=sr.TREE)}
TRIGGERS = as_blocks(read(TRIGGER_FILE), TRIGGER_FILE)
DECISIONS = as_blocks(read(bs.DECISIONS), bs.DECISIONS)
DECISION = {name[len("CWIC_st_"):]: block for rows in DECISIONS.values() for name, _, block in rows}


class StateCountry(ch.Country):
    """One country for the ledger's scripts. Stand-ins: the dynamic modifier is a switch, the ideas are a set, and
    stability is a number. What a step does outside the ledger is also kept in the twin's words."""

    def __init__(self, tag, day=START, effects=None):
        super().__init__(sr.market(), day)
        self.tags = {**self.tags, "KUW": 999 * ONE}
        self.saved.update({"KUW": 999 * ONE, "THIS.id": self.tags[tag], "stability": fp.raw("0.6")})
        self.effects = {**self.effects, **(EFFECTS if effects is None else effects)}
        self.arrays.setdefault("global.cwic_stock_level", [0] * len(self.array("quote")))
        self.ideas, self.outside = set(), []
        self.modifier, self.updates = False, 0
        self.date = day

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in SPECIAL:
                ordinary.append(row)
                continue
            super().execute(ordinary)
            ordinary = []
            key, _, arg = row
            if key in SHOCKS:
                passing, lasting = (self.value(f"cwic_stock_api_{name}_change") for name in ("temporary", "lasting"))
                self.outside.append(("host", passing, lasting) if key == SHOCKS[0] else
                                    ("asset", self.temp["cwic_stock_api_asset"] // ONE, passing, lasting))
                super().execute([row])                  # and the market's own steps put it in the queue
            elif key in sr.TREE:
                self.outside.append(("tree", key))
                super().execute([row])
            elif key == "add_stability":
                self.outside.append(("stability", self.value(arg)))
                self.saved["stability"] += self.value(arg)
            elif key == "add_timed_idea":
                assert int(get(arg, "days")) in (180, 365)
                self.ideas.add(get(arg, "idea"))
            elif key in ("add_ideas", "remove_ideas", "swap_ideas"):
                old, new = {"add_ideas": (None, arg), "remove_ideas": (arg, None)}.get(key) or (get(arg, "remove_idea"), get(arg, "add_idea"))
                assert old is None or old in self.ideas, "took away an idea the country does not have"
                assert new is None or new not in self.ideas, "gave an idea the country has"
                self.ideas = (self.ideas - {old}) | ({new} if new else set())
            elif key == "force_update_dynamic_modifier":
                assert self.modifier, "updated a modifier the country does not have"
                self.updates += 1
            else:
                assert get(arg, "modifier") == bs.MODIFIER
                assert self.modifier == (key == "remove_dynamic_modifier"), "the modifier was put on or taken off twice"
                self.modifier = key == "add_dynamic_modifier"
        super().execute(ordinary)

    def condition(self, key, op, arg):
        if key == "original_tag":
            return self.saved["THIS.id"] == self.tags[arg]
        if key == "has_dynamic_modifier":
            return self.modifier
        if key == "has_idea":
            return arg in self.ideas
        if key == "date":
            day = dt.date(*map(int, arg.split(".")))
            return {">": self.date > day, "<": self.date < day}[op]
        if key == "USA":
            return self.saved["THIS.id"] == self.tags["USA"] and self.limit(arg)       # one country at a time here
        if key in TRIGGERS:
            return self.limit(TRIGGERS[key]) == (arg == "yes")
        return super().condition(key, op, arg)

    def step(self, name, **inputs):
        self.temp.clear()
        for key, value in inputs.items():
            self.temp["cwic_st_" + key] = value * ONE
        self.run(name)


class Texts:
    """The text a player reads: keys, scripted texts and variables, resolved for a country as the game does."""

    def __init__(self):
        rows = re.findall(r'^ ([\w.]+):0 "(.*)"$', read(bs.YML), flags=re.MULTILINE)
        self.loc = dict(rows)
        assert len(self.loc) == len(rows)
        self.defined, self.used = {}, set()
        for _, _, block in parse(read(bs.SLOC)):
            self.defined[get(block, "name")] = [(get(row, "trigger"), get(row, "localization_key")) for key, _, row in block if key == "text"]

    def pick(self, country, name):
        for trigger, key in self.defined[name]:
            if trigger is None or country.limit(trigger):
                return key
        raise AssertionError(f"{name} says nothing")

    def read(self, country, key):
        self.used.add(key)
        text = re.sub(r"\[(GetCWICSt\w+)\]", lambda m: self.read(country, self.pick(country, m[1])), self.loc[key])
        return re.sub(r"\[\?([\w.^]+)\|(\d)\]", lambda m: fp.show(country.value(m[1]), int(m[2])), text)

    def plain(self, country, key):
        return MARKS.sub("", self.read(country, key))


@lru_cache(maxsize=None)
def condition_of(expression):
    return parse(expression)


class Pair(fs.Play):
    """A course made in the shipped script as well. difference holds the first figure in which the two part."""

    def __init__(self, tag, day=START, money="1000", k="20", effects=None, seated=True):
        c = self.country = StateCountry(tag, day, effects)
        c.saved.update({"currentMoney": fp.raw(money), "global.cwic_st_k": fp.raw(k), "global.cwic_stock_k": fp.raw(k), "global.year": day.year * ONE,
                        "display_income": 0, "grossdomesticproduct": 0})
        for slot in LOOKED_AT:                          # no quote until the course gives one
            c.array("quote")[slot] = c.array("level")[slot] = 0
        self.read = self.told = 0                       # lines of the script's log and of the twin's that were compared
        super().__init__(tag, day, money, k)
        if seated:
            c.step("cwic_st_seat")
            self.compare("seat")

    # --- the world both see --------------------------------------------------------------------------------------
    def now(self, day):
        self.country.date = day
        self.country.market(day=game_day(day))
        self.country.saved["global.year"] = day.year * ONE
        super().now(day)

    def refresh(self):
        super().refresh()
        fund = self.twin.fund
        for slot in fund.slots if fund else ():
            self.country.array("lots_out")[slot] = (self.others.get(slot, 0) + fund.book.lots[slot]) * ONE

    def scale(self, k):
        super().scale(k)
        self.country.saved["global.cwic_st_k"] = k

    def money(self, amount, held=0):
        super().money(amount, held)
        self.country.saved["currentMoney"], self.country.trade_held = amount, self.twin.trade_held

    def economy(self, gdp, income):
        super().economy(gdp, income)
        self.country.saved.update({"grossdomesticproduct": gdp, "display_income": income})

    def price(self, slot, quote, level, queued=ONE):
        super().price(slot, quote, level, queued)
        for name, value in (("quote", quote), ("level", level), ("next_mult", queued), ("next_add", 0)):
            self.country.array(name)[slot] = value

    def warn(self, *ideas):
        super().warn(*ideas)
        self.country.ideas = set(ideas)

    def default(self, on):
        super().default(on)
        (self.country.flags.add if on else self.country.flags.discard)("CWIC_DEFAULTED")

    def shut(self, slot, closed=True):
        super().shut(slot, closed)
        (self.country.closed.add if closed else self.country.closed.discard)(self.country.array("host")[slot])

    def cash(self, amount):
        super().cash(amount)
        self.country.saved["cwic_st_fund_cash"] = amount

    # --- the steps -----------------------------------------------------------------------------------------------
    def offered(self, key):
        """Whether the player finds the decision in the list. It must be there exactly on the days and in the states
        the pack says."""
        step = PACK.step[key]
        seen = self.country.limit(get(DECISION[key], "visible"))
        due = self.twin.may(step) and step.start <= self.date and (step.closes is None or self.date <= step.closes)
        if seen != due and self.difference is None:
            self.difference = f"{key} on {self.date}: the decision is {'shown' if seen else 'hidden'}"
        return seen

    def do(self, key):
        if self.offered(key):                           # the player's way; else the step itself, on a day of its own
            self.country.temp.clear()
            self.country.execute(get(DECISION[key], "complete_effect"))
        else:
            self.country.step("cwic_st_do", step=PACK.step[key].id, year=self.date.year, silent=0)
        done = super().do(key)
        self.compare(f"{key} on {self.date}", fresh=done)
        return done

    def pulse(self):
        """The day's one call, for an AI, against the twin's steps in its order."""
        c = self.country
        c.ai = True
        before = c.saved.get("global.cwic_st_settled", 0) // ONE
        c.step("cwic_st_pulse")
        self.twin.k = c.saved["global.cwic_st_k"]
        if 0 < before < self.date.year:
            self.twin.settle(self.date.year - 1)
        self.twin.day(self.date.year, ai=True)
        self.compare(f"the pulse of {self.date}")

    def day(self, ai=False):
        self.country.ai = ai
        self.country.step("cwic_st_day")
        super().day(ai)
        self.compare(f"the day {self.date}" + (", an AI's" if ai else ""))

    def settle(self, year):
        self.country.step("cwic_st_settle_year", year=year)
        super().settle(year)
        self.compare(f"settle {year}", fresh=True)

    def week(self, week, k):
        c = self.country
        c.market(week=week)
        c.saved["global.cwic_stock_k"] = k
        if "cwic_st_has_fund" in c.flags:               # as the market's weekly step does
            c.step("cwic_st_fund_week")
        super().week(week, k)
        self.compare(f"week {week}", fresh=k > 0)

    # --- the comparison -------------------------------------------------------------------------------------------
    def figure(self, expression):
        """What the script keeps for a figure: a condition counts 1 or 0, and a cell that is not there 0, as in the game."""
        c = self.country
        if " = " in expression:
            return c.limit(condition_of(expression)) * ONE
        return c.value(expression) if "^" not in expression or expression.split("^")[0] in c.arrays else 0

    def apart(self, fresh):
        """The first thing in which the script and the twin part, in words: the log, whole arrays (the cells of other
        countries' entries stay empty), what happened outside the ledger, then every figure the fixture logs."""
        c, t = self.country, self.twin
        logged, due = [line.split(";") for line in c.logs[self.read:] if line.startswith("CWIC_STATE;")], t.lines[self.told:]
        self.read, self.told = len(c.logs), len(t.lines)
        if len(logged) != len(due) or not all(map(fs.same_line, logged, due)):
            return f"the script logged {logged}, the twin {due}"
        wholes = [(name, c.arrays["cwic_st_" + name], getattr(t, name)) for name in CELLS]
        wholes.append(("what happened outside", c.outside, [event for event in t.events if event[0] != "corporation"]))
        if t.fund:
            lots = c.arrays.get("cwic_stock_lots") or [0] * len(t.fund.book.lots)
            wholes.append(("lots", lots[:len(t.fund.book.lots)], [n * ONE for n in t.fund.book.lots]))
        cells = ((expression, self.figure(expression), want) for _, expression, want in fs.figures(self, fresh) if want is not None)
        return next((f"{name}: the script has {got}, the twin {want}" for rows in (wholes, cells) for name, got, want in rows if got != want), None)

    def compare(self, where, fresh=False):
        if self.difference is None:
            found = self.apart(fresh)
            self.difference = found and f"{where}: {found}"


def played(tag, seed, effects=None, look=None):
    """A course of chance in both, stopped at the first difference."""
    return fs.course(tag, seed, partial(Pair, effects=effects), look=look)


# --- a fault each, planted into the shipped text ------------------------------------------------------------------
# (file, old, new, the ledgers whose courses may show it)
FAULTS = (
    ("engine", "subtract = cwic_vc_carry } }", "add = cwic_vc_carry } }", "ENG"),
    ("engine", "add_to_temp_variable = { cwic_st_whole = 1 }", "add_to_temp_variable = { cwic_st_whole = 0 }", "ENG"),
    ("engine", "NOT = { check_variable = { cwic_st_cash > cwic_fin_free } }", "NOT = { check_variable = { cwic_st_cash > 99999 } }", "ENG"),
    ("engine", "set_temp_variable = { cwic_fin_cost = { value = cwic_st_amount multiply = global.cwic_st_k divide = 1000 } }",
     "set_temp_variable = { cwic_fin_cost = { value = cwic_st_amount multiply = global.cwic_st_k divide = 1001 } }", "ENG"),
    ("engine", "add_to_variable = { cwic_st_c_received = cwic_st_amount }", "add_to_variable = { cwic_st_c_received = 0 }", "USA"),
    ("engine", "set_variable = { cwic_st_notes^2 = cwic_st_notes^1 }", "set_variable = { cwic_st_notes^2 = cwic_st_notes^0 }", "KUW"),
    ("engine", "set_variable = { cwic_st_note_years^1 = cwic_st_note_years^0 }", "set_variable = { cwic_st_note_years^1 = 0 }", "KUW"),
    ("engine", "limit = { check_variable = { cwic_st_was = 0 } check_variable = { cwic_st_ready = 1 } }\n\t\t\tset_variable",
     "limit = { check_variable = { cwic_st_was < 2 } check_variable = { cwic_st_ready = 1 } }\n\t\t\tset_variable", "USA"),
    ("engine", "set_variable = { cwic_st_until^cwic_st_slot = cwic_st_year }\n\t\t\tset_temp_variable = { cwic_st_done = 1 }", "set_temp_variable = { cwic_st_done = 1 }", "USA"),
    ("engine", "NOT = { check_variable = { cwic_st_mode^cwic_st_slot = cwic_st_arg } }", "always = yes", "USA ENG KUW"),
    ("engine", "set_variable = { cwic_st_mode_year^cwic_st_slot = cwic_st_year }", "", "ENG"),
    ("engine", "limit = { cwic_st_market_shaken = yes }", "limit = { always = yes }", "ENG USA"),
    ("engine", "set_temp_variable = { cwic_st_code = { value = cwic_st_slot add = 100 } }", "set_temp_variable = { cwic_st_code = { value = cwic_st_slot add = 101 } }", "ENG"),
    ("engine", "divide_temp_variable = { cwic_st_ratio = cwic_st_duty_factor }", "multiply_temp_variable = { cwic_st_ratio = 1 }", "ENG"),
    ("engine", "multiply_temp_variable = { cwic_st_ratio = global.cwic_stock_next_mult^cwic_st_asset }", "", "ENG"),
    ("engine", "set_temp_variable = { cwic_st_ratio = cwic_st_size_lowest }", "set_temp_variable = { cwic_st_ratio = 0 }", "ENG"),
    ("engine", "set_temp_variable = { cwic_st_ratio = cwic_st_size_highest }", "set_temp_variable = { cwic_st_ratio = 9 }", "ENG"),
    ("engine", "limit = { check_variable = { cwic_st_ratio < 0 } }", "limit = { always = no }", "USA"),
    ("engine", "check_variable = { cwic_st_sold^cwic_st_slot = cwic_st_index }", "always = yes", "ENG"),
    ("engine", "limit = { check_variable = { cwic_st_final = 1 } check_variable = { cwic_st_kind = 1 } }", "limit = { check_variable = { cwic_st_final = 1 } }", "USA"),
    ("engine", "add_to_variable = { cwic_st_sold^cwic_st_slot = 1 }", "add_to_variable = { cwic_st_sold^cwic_st_slot = 2 }", "ENG"),
    ("engine", "\t\tmultiply_temp_variable = { cwic_st_amount = -1 }\n", "", "ENG"),
    ("engine", "clear_variable = cwic_st_swing", "set_variable = { cwic_st_swing = 1 }", "USA"),
    ("engine", "set_variable = { cwic_st_fee_sell = cwic_st_new_sell }", "set_variable = { cwic_st_fee_sell = cwic_st_new_buy }", "ENG"),
    ("engine", "divide = cwic_st_duty_factor subtract = 1 } }", "subtract = 1 } }", "ENG"),
    ("engine", "set_variable = { cwic_st_duty_factor = cwic_st_new_factor }", "", "ENG"),
    ("engine", "NOT = { check_variable = { cwic_st_year < cwic_st_ends } }", "check_variable = { cwic_st_year > cwic_st_ends }", "USA ENG"),
    ("engine", "set_temp_variable = { cwic_st_code = { value = cwic_st_e add = 120 } }", "set_temp_variable = { cwic_st_code = { value = cwic_st_e add = 121 } }", "USA"),
    ("engine", "check_variable = { cwic_st_tr_year^cwic_st_t < cwic_st_year } }", "check_variable = { cwic_st_tr_year^cwic_st_t > 0 } }", "ENG USA"),
    ("engine", "set_variable = { cwic_st_unpaid^cwic_st_slot = { value = 1 subtract = cwic_st_paid_ok } }", "", "ENG"),
    ("engine", "multiply = cwic_st_size_mark } }", "multiply = 0.4 } }", "USA"),
    ("engine", "check_variable = { global.cwic_stock_quote^cwic_st_share > 0 }", "always = yes", "USA"),
    ("engine", "set_temp_variable = { cwic_st_amount = cwic_st_owing }", "set_temp_variable = { cwic_st_amount = 1 }", "USA"),
    ("engine", "add_to_variable = { cwic_st_fund_cash = cwic_st_yield }", "", "KUW"),
    ("engine", "set_temp_variable = { cwic_st_most = { value = cwic_fin_free multiply = cwic_st_size_of_cash multiply = 1000 } }",
     "set_temp_variable = { cwic_st_most = { value = currentMoney multiply = cwic_st_size_of_cash multiply = 1000 } }", "KUW"),
    ("engine", "subtract = cwic_st_fund_cash subtract = cwic_stock_cost_total } }", "subtract = cwic_st_fund_cash } }", "KUW"),
    ("engine", "subtract_from_temp_variable = { cwic_st_due = cwic_st_part }", "", "KUW"),
    ("engine", "set_variable = { cwic_st_fund_fill = 0 }", "", "KUW"),
    ("engine", "limit = { check_variable = { cwic_st_rest = 0 } }", "limit = { check_variable = { cwic_st_rest = 1 } }", "KUW"),
    ("engine", "set_variable = { cwic_st_fund_dealt_week = global.cwic_stock_week }", "", "KUW"),
    ("engine", "limit = { check_variable = { cwic_st_turn > 2 } }", "limit = { check_variable = { cwic_st_turn > 3 } }", "KUW"),
    ("engine", "limit = { check_variable = { cwic_st_gap > cwic_st_band } }", "limit = { check_variable = { cwic_st_gap > 0 } }", "KUW"),
    ("engine", "{ value = cwic_st_fund_cash multiply = cwic_st_size_order }", "{ value = cwic_st_fund_cash multiply = 0.5 }", "KUW"),
    ("engine", "subtract = cwic_stock_cost_total multiply = cwic_st_size_order }", "multiply = cwic_st_size_order }", "KUW"),
    ("engine", "subtract = global.cwic_stock_lots_out^cwic_st_basket } }", "} }", "KUW"),
    ("engine", "add = cwic_st_fund_cash subtract = cwic_st_before } }", "} }", "KUW"),
    ("engine", "set_variable = { cwic_st_fund_draw = 0 }", "", "KUW"),
    ("engine", "set_variable = { global.cwic_st_log_mark = cwic_stock_mark_total }", "set_variable = { global.cwic_st_log_mark = cwic_stock_cost_total }", "KUW"),
    ("engine", "set_variable = { global.cwic_st_log_owed = cwic_fin_owed }", "set_variable = { global.cwic_st_log_owed = 0 }", "ENG"),
    ("engine", "set_temp_variable = { cwic_stock_api_temporary_change = 0 }", "set_temp_variable = { cwic_stock_api_temporary_change = 0.01 }", "ENG"),
    ("tables", "set_variable = { cwic_st_state^3 = 1 }", "", "ENG"),
    ("tables", "set_temp_variable = { cwic_st_cost = 444.62 }", "set_temp_variable = { cwic_st_cost = 444.61 }", "ENG"),
    ("tables", "add_stability = -0.03", "add_stability = -0.02", "ENG"),
    ("tables", "clamp_temp_variable = { var = cwic_st_margin min = 40 max = 100 }", "", "USA"),
    ("tables", "set_temp_variable = { cwic_st_new_swing = 0.95 }", "", "ENG"),
    ("tables", "add_to_variable = { cwic_st_mod_industrial_capacity_factory = 0.01 }", "", "ENG USA"),
)


def crowded(rows, where):
    """Every NOT that holds more than one condition. The game reads NOT = { a b } as "neither a nor b"; with one
    condition inside, no reading is in doubt."""
    for key, _, value in rows:
        if isinstance(value, list):
            if key and key.upper() == "NOT" and len(value) != 1:
                yield f"{where}: NOT = {{ {' '.join(row[0] for row in value)} }}"
            yield from crowded(value, where)


def planted(file, old, new):
    text = TEXTS[file]
    assert text.count(old) >= 1, (file, old)
    return {**EFFECTS, **as_blocks(text.replace(old, new, 1), file)}


class Courses(unittest.TestCase):
    """The script against the twin on courses of their own."""

    def test_the_script_and_the_twin_never_part(self):
        met, done = set(), set()
        for tag in DATA["ledgers"]:
            for seed in range(9 if tag == "KUW" else 14):
                pair = played(tag, seed)
                self.assertIsNone(pair.difference, f"{tag}, course {seed}")
                met |= pair.met
                done |= pair.done
        self.assertEqual(done, set(sr.ACTIONS), "every kind of step was taken")
        for scenes in fs.SCENES.values():
            for scene in scenes:
                pair = scene(Pair)
                self.assertIsNone(pair.difference, scene.__name__)
                pair.note_what_was_met()
                met |= pair.met
        wanted = {("stake", state) for state in (sr.NONE, sr.HELD, sr.ENDED, sr.REFUSED)}
        wanted |= {("guarantee", state) for state in range(5)} | {("support", state) for state in range(4)}
        wanted |= {("rule", state) for state in range(4)} | {("fund", sr.NONE), ("fund", sr.HELD), "unpaid", "owed"}
        wanted |= {("note", sr.LAPSED_NOTE), ("note", sr.ENDED_NOTE), ("note", sr.CALLED_NOTE)}
        self.assertEqual(wanted - met, set(), "a state no course reached")

    def seen(self, tag):
        """Each fault planted for a ledger parts the script from the twin within a few courses. A fault that several
        ledgers may show is tried in the first of them, then in the next."""
        missed = []
        for file, old, new, tags in FAULTS:
            if tags.split()[0] == tag:
                effects = planted(file, old, new)
                if not any(self.fails(scene, partial(Pair, effects=effects)) for scene in fs.SCENES[tag]) and not any(
                        self.fails(played, other, seed, effects) for seed in range(1, 9) for other in tags.split()):
                    missed.append(old)
        self.assertEqual(missed, [], "faults the comparison does not see")

    def test_faults_planted_for_the_united_kingdom_are_seen(self):
        self.seen("ENG")

    def test_faults_planted_for_the_united_states_are_seen(self):
        self.seen("USA")

    def test_faults_planted_for_kuwait_are_seen(self):
        self.seen("KUW")

    @staticmethod
    def fails(play, *args):
        try:
            return play(*args).difference is not None
        except AssertionError:
            return True


class TheFund(unittest.TestCase):
    def fund(self, day=dt.date(1953, 1, 5), gdp="30"):
        pair = Pair("KUW", day)
        pair.economy(fp.raw(gdp), fp.raw("0.4"))
        for slot, price in zip(pair.twin.fund.slots, ("120", "240", "300")):
            pair.price(slot, fp.raw(price), fp.raw(price))
        return pair

    def test_the_most_one_order_may_carry(self):
        # The gross of an order stays under 9,000 treasury units: far above any country's cap, so no course meets it.
        for points, k, lots in (("100", "20", 1000), ("60000", "15", 1000), ("60001", "15", 999), ("600000", "30", 50), ("0", "20", 1000)):
            pair = self.fund()
            slot = pair.twin.fund.slots[0]
            pair.price(slot, fp.raw(points), fp.raw(points))
            pair.country.saved["global.cwic_stock_k"] = fp.raw(k)
            pair.country.step("cwic_st_read_lot", basket=slot)
            unit = pair.twin.fund.unit(slot, fp.raw(k))
            self.assertEqual(pair.country.temp["cwic_st_unit"], unit)
            self.assertEqual(pair.country.temp["cwic_st_largest"], lots * ONE, (points, k))
            if unit:
                self.assertEqual(pair.twin.fund.most(unit), lots)

    def test_a_fund_that_was_there_before_the_campaign_starts_at_its_cap(self):
        pair = self.fund(dt.date(1980, 1, 1))
        self.assertTrue(pair.twin.fund.set_up)
        pair.week(1, fp.raw("10"))
        self.assertEqual(pair.twin.fund.book.cash, 3000 * ONE, "a tenth of the national product, in thousandths")
        self.assertIsNone(pair.difference)

    def test_a_fund_set_up_in_the_campaign_starts_empty_and_takes_in_a_part_of_the_revenue(self):
        pair = self.fund()
        self.assertTrue(pair.do("take_fund"))
        pair.week(13, fp.raw("20"))
        self.assertEqual(pair.twin.fund.book.cash, 0)
        pair.now(dt.date(1954, 1, 1))
        pair.settle(1953)
        # A tenth of twelve months at 0.4 a month: 0.48 units, 480 thousandths.
        self.assertEqual((pair.twin.fund.book.cash, pair.twin.money), (480 * ONE, fp.raw("999.52")))
        pair.now(dt.date(1955, 1, 1))
        pair.settle(1954)
        self.assertEqual(pair.twin.fund.interest, fp.raw("21.6"), "four and a half per cent of 480")
        self.assertIsNone(pair.difference)

    def test_the_managers_bring_the_baskets_to_the_mandate_and_then_leave_them(self):
        pair = self.fund(dt.date(1980, 1, 1), gdp="300")
        k = fp.raw("12")
        pair.do("fund_wide")
        for week in (13, 26):
            pair.week(week, k)
        fund = pair.twin.fund
        total = fund.value(k) + fund.book.cash
        weights = PACK.by_key["fund"].modes[1]["weights"]
        for key, slot in zip(sr.FUND_ASSETS, fund.slots):
            part = fund.unit(slot, k) * fund.book.lots[slot] / total
            self.assertAlmostEqual(part, weights[key], delta=0.02, msg=key)
        self.assertEqual(fund.dealt_week, 13, "nothing is out of its band at the second quarter")
        pair.do("fund_bonds")
        pair.week(39, k)
        self.assertEqual(sum(fund.book.lots), 0, "the whole fund in cash")
        self.assertIsNone(pair.difference)

    def test_a_call_pays_a_quarter_of_the_fund(self):
        pair = self.fund(dt.date(1980, 1, 1), gdp="300")
        k = fp.raw("12")
        pair.scale(k)
        pair.do("fund_newyork")
        pair.week(13, k)
        fund = pair.twin.fund
        before, money = fund.value(k) + fund.book.cash, pair.twin.money
        self.assertTrue(pair.do("draw_fund"))
        self.assertFalse(pair.do("draw_fund"), "one call at a time")
        pair.week(14, k)
        paid = (pair.twin.money - money) * 1000 + pair.twin.carry
        self.assertAlmostEqual(paid / before, 0.25, delta=0.005, msg="less the charges of the sale")
        self.assertAlmostEqual(pair.twin.received / ONE, paid / k, delta=0.01)
        self.assertTrue(pair.do("draw_fund"), "the next call may follow")
        self.assertIsNone(pair.difference)

    def test_no_income_and_no_product_leave_the_fund_alone(self):
        pair = self.fund()
        pair.do("take_fund")
        pair.economy(0, 0)
        pair.now(dt.date(1954, 1, 1))
        pair.settle(1953)
        pair.week(13, fp.raw("20"))
        self.assertEqual((pair.twin.fund.book.cash, pair.twin.money), (0, fp.raw("1000")))
        self.assertIsNone(pair.difference)

    def test_a_fund_that_cannot_sell_buys_with_what_cash_and_room_it_has(self):
        pair = fs.with_little_cash(Pair)
        fund = pair.twin.fund
        london, newyork, _ = fund.slots
        self.assertGreater(fund.book.lots[london], 0, "London is shut: its shares are kept")
        self.assertTrue(0 < fund.book.cash < 100 * ONE, "nearly all the cash is spent, and none is owed")
        self.assertEqual(fund.dealt_week, 26)
        pair = fs.with_little_room(Pair)
        fund = pair.twin.fund
        self.assertTrue(0 < fund.limit() - fund.book.cost_total < 100 * ONE, "nearly at the cap, and not over it")


class Holdings(unittest.TestCase):
    def test_a_year_the_treasury_cannot_pay_gives_nothing_and_is_not_made_up_later(self):
        pair = fs.a_lean_treasury(Pair)
        twin, slot = pair.twin, PACK.by_key["leyland"].slot
        self.assertIsNone(pair.difference)
        self.assertEqual(twin.unpaid[slot], ONE)
        self.assertAlmostEqual(twin.y_paid / ONE, 36.6534 + 17.85195, places=3, msg="Rolls-Royce and the lifeboat are paid, Leyland is not")
        self.assertNotIn(PACK.by_key["leyland"], twin.giving())
        paid = twin.paid
        pair.now(dt.date(1979, 1, 1))
        pair.money(fp.raw("1000"))
        pair.settle(1978)
        self.assertEqual((twin.unpaid[slot], twin.paid - paid), (0, twin.y_paid))
        self.assertAlmostEqual(twin.y_paid / ONE, 863.82 + 13.4372, places=3, msg="the year's own money, for Leyland and Rolls-Royce")
        self.assertIsNone(pair.difference)


class Guarantees(unittest.TestCase):
    def test_a_guarantee_is_called_when_the_share_has_lost_half_its_level(self):
        chrysler = PACK.by_key["chrysler"]
        slot = chrysler.slot
        borrowed = next(amount for first, amount in reversed(chrysler.owed) if first <= 1980)
        for share, state in (("0.45", sr.CALLED), ("0.5", sr.HELD), ("0", sr.HELD), ("1", sr.HELD)):
            pair = fs.guaranteed(Pair, share)
            self.assertIsNone(pair.difference, share)
            self.assertEqual(pair.twin.state[slot], state * ONE, share)
            if state == sr.CALLED:
                self.assertEqual(pair.twin.paid, borrowed, "the Treasury pays what the firm has borrowed")
                self.assertEqual(pair.twin.notes[0], (sr.CALLED_NOTE + slot) * ONE)
            else:
                self.assertEqual(pair.twin.paid, 0, "a guarantee that holds costs nothing")
                self.assertGreater(pair.twin.received, 0, "and earns its fee")


class Payments(unittest.TestCase):
    def test_the_fund_gets_no_more_than_half_of_what_the_treasury_may_spend(self):
        pair = fs.a_year_for_the_fund(Pair)
        self.assertIsNone(pair.difference)
        self.assertEqual(pair.twin.money, fp.raw("80"), "half of the forty that no trade bill waits for")
        self.assertEqual(pair.twin.fund.book.cash, fp.raw("20000"))


class LeftAlone(unittest.TestCase):
    """What a ledger does if nobody takes a decision."""

    def test_what_can_lapse_lapses_and_costs_what_the_pack_says(self):
        pair = fs.left_alone("ENG", Pair)
        twin = pair.twin
        self.assertIsNone(pair.difference)
        states = {entry.key: twin.state[entry.slot] // ONE for entry in twin.entries}
        self.assertEqual(states, {"rolls_royce": sr.REFUSED, "leyland": sr.REFUSED, "bp": sr.HELD, "telecom": sr.HELD, "lifeboat": sr.REFUSED,
                                  "bp_floor": sr.NONE, "stamp_duty": sr.HELD, "exchange_control": sr.HELD},
                         "the floor is only for a sale that was made")
        self.assertEqual((twin.paid, twin.received, twin.money), (0, 0, fp.raw("1000")))
        self.assertEqual(twin.swing, fp.raw(DATA["design"]["control_kept_swing"]), "exchange control is still there after 1979")
        self.assertEqual(twin.events, [("stability", fp.raw("-0.02")), ("host", fp.raw("-0.1"), 0), ("stability", fp.raw("-0.03"))])
        pair = fs.left_alone("USA", Pair)
        twin = pair.twin
        self.assertIsNone(pair.difference)
        states = {entry.key: twin.state[entry.slot] // ONE for entry in twin.entries}
        self.assertEqual(states, {"lockheed": sr.REFUSED, "chrysler": sr.REFUSED, "liquidity": sr.REFUSED, "margin": sr.HELD, "iet": sr.REFUSED,
                                  "commissions": sr.HELD})
        self.assertEqual((twin.fee_buy, twin.fee_sell), (fp.raw("0.00815"),) * 2, "commissions stay fixed after 1975")
        self.assertEqual(pair.country.saved[TIMER], 24 * ONE)


class Record(unittest.TestCase):
    """An AI country on the record's course, called once a day as the game calls it."""

    def test_the_pulse_takes_the_records_course(self):
        for tag in DATA["ledgers"]:
            want, _ = sr.historical_course(PACK, tag)
            pair = Pair(tag, START, seated=False)
            pair.country.saved.update({"global.cwic_stock_k": fp.raw("20"), "global.cwic_stock_week": 220 * ONE})
            days = sorted({START} | {step.record for step in PACK.record_steps(tag)} | {last + dt.timedelta(1) for _, last in PACK.closing(tag)}
                          | {dt.date(year, 1, 1) for year in range(1950, sr.LAST_YEAR + 1)})
            for day in days:
                pair.now(day)
                for slot, level in sr.at_record(PACK, day).items():
                    pair.price(slot, level, level)
                pair.pulse()
                self.assertIsNone(pair.difference, tag)
            twin = pair.twin
            for name in ("state", "since", "until", "sold", "tr_year", "tr_ratio", "notes", "note_years", "paid", "received", "money", "carry", "owed", "events"):
                self.assertEqual(getattr(twin, name), getattr(want, name), f"{tag}: {name}")
            self.assertTrue(all(ratio == ONE for ratio, year in zip(twin.tr_ratio, twin.tr_year) if year), "every sale at the record's price brings the record's sum")
            self.assertFalse(any(state in (sr.REFUSED * ONE, sr.CALLED * ONE) for state in twin.state), "nothing lapses and nothing is called")

    def test_the_first_day_notes_the_year_and_settles_nothing(self):
        pair = Pair("ENG", dt.date(1949, 12, 20), seated=False)
        pair.country.saved.update({"global.cwic_stock_k": fp.raw("20"), "global.cwic_stock_week": 250 * ONE})
        pair.pulse()
        self.assertIn(bs.FLAG, pair.country.flags)
        self.assertEqual(pair.country.saved["global.cwic_st_last_day"], pair.country.saved["global.cwic_stock_day"])
        self.assertEqual(pair.twin.y_year, 0)
        for day in (dt.date(1949, 12, 31), dt.date(1950, 1, 1), dt.date(1950, 1, 2)):
            pair.now(day)
            pair.pulse()
        self.assertEqual(pair.twin.y_year, 1949 * ONE)
        self.assertEqual(sum(line.startswith("CWIC_STATE;settle;") for line in pair.country.logs), 1)
        self.assertIsNone(pair.difference)

    def test_only_the_countries_of_the_pack_keep_a_ledger(self):
        country = StateCountry("JAP")
        country.step("cwic_st_seat")
        self.assertNotIn(bs.FLAG, country.flags)

    def test_a_campaign_that_begins_later_finds_the_records_steps_taken(self):
        pair = Pair("ENG", dt.date(1980, 1, 1))
        twin = pair.twin
        self.assertIsNone(pair.difference)
        self.assertEqual(twin.events, [], "nothing happens outside the ledger, and no money moves")
        self.assertEqual((twin.money, twin.paid, twin.received), (fp.raw("1000"), 0, 0))
        states = {entry.key: twin.state[entry.slot] // ONE for entry in twin.entries}
        self.assertEqual(states, {"rolls_royce": sr.HELD, "leyland": sr.HELD, "bp": sr.HELD, "telecom": sr.HELD, "lifeboat": sr.HELD, "bp_floor": sr.NONE,
                                  "stamp_duty": sr.HELD, "exchange_control": sr.ENDED})
        self.assertEqual(twin.sold[PACK.by_key["bp"].slot], 2 * ONE)
        self.assertEqual(twin.since[PACK.by_key["lifeboat"].slot], 1973 * ONE)
        twin, lockheed = Pair("USA", dt.date(1980, 1, 1)).twin, PACK.by_key["lockheed"].slot
        self.assertEqual((twin.state[lockheed], twin.until[lockheed]), (sr.ENDED * ONE, 1977 * ONE))
        pair = Pair("KUW", dt.date(1980, 1, 1))
        self.assertIn("cwic_st_has_fund", pair.country.flags)
        self.assertEqual(pair.twin.mode[PACK.by_key["fund"].slot], ONE, "since 1974 the record holds shares in three markets")

    def test_a_ledger_kept_before_an_entry_or_a_sale_was_added_grows_to_fit(self):
        pair = Pair("ENG", dt.date(1980, 1, 1))
        for name in CELLS:
            pair.country.arrays["cwic_st_" + name] = pair.country.arrays["cwic_st_" + name][:2]
        pair.country.step("cwic_st_day")
        self.assertEqual({name: len(pair.country.arrays["cwic_st_" + name]) for name in CELLS},
                         {**dict.fromkeys(bs.ENTRY_ARRAYS, len(PACK.entries)), **dict.fromkeys(bs.SALE_ARRAYS, len(PACK.tranches)), **dict.fromkeys(bs.NOTE_ARRAYS, sr.NOTES)})
        self.assertEqual(pair.country.arrays["cwic_st_state"][0], ONE)


class RealShocks(unittest.TestCase):
    """What the ledger sends to the market, as the market's own steps put it in the queue, for every listing."""

    def moved(self, tag, day, play):
        pair = Pair(tag, day)
        c = pair.country
        for slot in LOOKED_AT:
            pair.price(slot, 100 * ONE, 100 * ONE)
        for slot in range(len(c.array("quote"))):
            c.array("quote")[slot] = 100 * ONE
        self.assertEqual((set(c.array("next_add")), set(c.array("next_mult"))), ({0}, {ONE}), "nothing waits for Monday")
        c.temp.clear()
        play(c)
        return ({slot: now / ONE for slot, now in enumerate(c.array("next_add")) if now},
                {slot: now / ONE for slot, now in enumerate(c.array("next_mult")) if now != ONE})

    def test_support_that_is_not_given_sends_the_host_down_for_a_time(self):
        def lose(c):
            c.temp.update(cwic_st_slot=PACK.by_key["liquidity"].slot * ONE, cwic_st_year=1987 * ONE, cwic_st_silent=0)
            c.run("cwic_st_lapse")
        passing, lasting = self.moved("USA", dt.date(1987, 10, 26), lose)
        self.assertEqual(lasting, {})
        self.assertTrue({0, 2, 7, 8, 134} <= set(passing), "New York's basket and its companies")
        self.assertFalse({1, 3, 4, 5, 6} & set(passing), "and no other host's")
        self.assertEqual(set(passing.values()), {-0.1})

    def test_a_refused_guarantee_sends_the_firms_own_share_down_for_good(self):
        def refuse(c):
            c.temp.update(cwic_st_step=PACK.step["refuse_chrysler"].id * ONE, cwic_st_year=1980 * ONE, cwic_st_silent=0)
            c.run("cwic_st_do")
        passing, lasting = self.moved("USA", dt.date(1980, 5, 1), refuse)
        self.assertEqual(passing, {})
        self.assertEqual(list(lasting), [PACK.by_key["chrysler"].share])
        self.assertAlmostEqual(lasting[PACK.by_key["chrysler"].share], 0.4, places=4)

    def duty(self, *keys):
        def change(c):
            for key in keys:
                c.temp.clear()
                c.temp.update(cwic_st_step=PACK.step[key].id * ONE, cwic_st_year=1960 * ONE, cwic_st_silent=0)
                c.run("cwic_st_do")
        return change

    def test_a_duty_raised_and_put_back_leaves_prices_where_they_were(self):
        passing, lasting = self.moved("ENG", dt.date(1960, 5, 2), self.duty("duty_higher"))
        self.assertEqual(passing, {})
        self.assertEqual(set(lasting.values()), {0.93115}, "a law of two per cent")
        self.assertIn(3, lasting)
        self.assertFalse({0, 1, 2, 4, 5, 6, 7, 8} & set(lasting), "London's listings only")
        passing, lasting = self.moved("ENG", dt.date(1960, 5, 2), self.duty("duty_higher", "duty_law"))
        self.assertEqual(passing, {})
        self.assertTrue(all(abs(value - 1) < 0.0002 for value in lasting.values()), lasting)

    def test_a_change_of_the_duty_neither_helps_nor_hurts_a_sale_of_the_same_week(self):
        brought = {}
        for change in ((), ("duty_higher",), ("duty_none",)):
            pair = Pair("ENG", dt.date(1977, 6, 13))
            level = PACK.by_key["bp"].tranches[0].level
            pair.price(3, level, level)
            for key in (*change, "sell_bp_1977"):
                self.assertTrue(pair.do(key))
            self.assertIsNone(pair.difference)
            brought[change] = pair.twin.received / ONE
        self.assertAlmostEqual(brought[()], 977.424, places=3)
        for change, amount in brought.items():
            self.assertAlmostEqual(amount, brought[()], delta=0.05, msg=change)


class Screen(unittest.TestCase):
    """What a player reads: the ledger's window, the stock screen's two views, the decisions' own words."""

    @classmethod
    def setUpClass(cls):
        cls.texts = Texts()

    def seen(self, tag, seeds, look):
        for seed in seeds:
            pair = played(tag, seed, look=look)
            self.assertIsNone(pair.difference)

    def test_every_entry_says_what_state_it_is_in(self):
        said, names = {}, set()

        def look(pair):
            c, t = pair.country, pair.twin
            for entry in t.entries:
                state = t.state[entry.slot] // ONE
                row = self.texts.plain(c, f"CWIC_st_row_{entry.slot}")
                self.assertTrue(row.strip(), f"{entry.key} in state {state} on {pair.date} says nothing")
                c.temp["v"] = entry.slot * ONE
                self.assertEqual(self.texts.plain(c, "CWIC_st_view_status"), row, "the screen says what the ledger says")
                name = ([entry.name] + [row["name"] for row in entry.node.get("renamed", []) if dt.date.fromisoformat(row["from"]) <= pair.date])[-1]
                names.add(name)
                self.assertEqual(self.texts.plain(c, "CWIC_st_view_name"), name)
                self.assertEqual(self.texts.plain(c, f"CWIC_st_name_{entry.slot}"), name if state == sr.HELD else entry.name)
                if entry.kind == "fund":
                    self.assertTrue(self.texts.plain(c, "CWIC_st_fund_line_1").startswith(name + ": "))
                said.setdefault((entry.key, state, t.unpaid[entry.slot] // ONE), set()).add(re.sub(r"\d", "0", row))
        for tag in DATA["ledgers"]:
            self.seen(tag, (1, 2, 3), look)
        look(fs.a_lean_treasury(Pair))
        self.assertTrue({"Kuwait Investment Board", "Kuwait Investment Office"} <= names, "a later name takes the place of the first on its day")
        self.assertEqual(said["leyland", sr.HELD, 1], {"the year's money was not paid"})
        self.assertEqual({len(words) for (key, state, _), words in said.items() if state in (sr.ENDED, sr.CALLED)}, {1})
        longest = max((len(words), words, key) for (key, _, _), rows in said.items() for words in rows)
        self.assertLessEqual(longest[0], bs.VIEW_CELL, longest)

    def test_the_lines_fit_and_say_something(self):
        limits = {"CWIC_st_view_title": 60, **{f"CWIC_st_view_line_{n}": bs.VIEW_LINE for n in range(1, bs.LINES + 1)}, "CWIC_st_market_line": bs.MARKET_LINE}
        fund = {f"CWIC_st_fund_line_{n}": bs.VIEW_LINE for n in (1, 2, 3)}
        header = 88                                     # what a header line of 16-point text holds
        longest = {}

        def look(pair):
            c = pair.country
            c.step("cwic_st_view_refresh")
            self.assertEqual(c.arrays["cwic_st_view_rows"], [entry.slot * ONE for entry in pair.twin.entries])
            self.assertEqual(c.arrays["cwic_st_view_notes"], [n * ONE for n in range(sr.NOTES) if pair.twin.notes[n]])
            c.saved["cwic_stock_screen_slot"] = random.Random(str(pair.date)).choice(LOOKED_AT) * ONE
            for key, limit in {**limits, **(fund if pair.tag == "KUW" else {})}.items():
                words = self.texts.plain(c, key)
                self.assertTrue(words.strip() or key == "CWIC_st_market_line", key)
                self.assertNotIn("[", words, key)
                longest[key] = max(longest.get(key, (0, "")), (len(words), words))
            for n, _ in enumerate(c.arrays["cwic_st_view_notes"]):
                c.temp["v"] = n * ONE
                words = self.texts.plain(c, "CWIC_st_view_note")
                self.assertTrue(words.startswith(str(pair.twin.note_years[n] // ONE)), words)
                longest["note"] = max(longest.get("note", (0, "")), (len(words), words))
            lines = [key for _, key, _, title, *_ in bs.header_texts(PACK, pair.tag) if not title and "_row_" not in key and "_name_" not in key]
            for key in lines:
                words = self.texts.plain(c, key)
                self.assertTrue(words.strip() or "note" in key, key)
                longest["header"] = max(longest.get("header", (0, "")), (len(words), words))
        for tag in DATA["ledgers"]:
            self.seen(tag, (1, 2), look)
        for key, (length, words) in longest.items():
            limit = {**limits, **fund, "note": bs.VIEW_LINE, "header": header}[key]
            self.assertLessEqual(length, limit, f"{key}: {words!r}")

    def test_the_report_of_a_closed_share_account_prints_what_was_paid(self):
        country = StateCountry("CAN")
        country.saved.update(cwic_stock_closed_positions=7 * ONE, cwic_stock_closed_cash=fp.raw("1.093"))
        self.assertIn(r"Positions closed: 7\nPaid into the treasury: 1.093 treasury units", self.texts.plain(country, "CWIC_st_closed_book_desc"))

    def test_the_screen_marks_text_with_its_own_pens_only(self):
        for key, text in self.texts.loc.items():
            if key.startswith(("CWIC_st_view_", "CWIC_st_fund_line_", "CWIC_st_fund_none", "CWIC_st_market_")):
                self.assertEqual(set(MARKS.findall(text)) - {"\u00a7R", "\u00a7H", "\u00a7G", "\u00a7!"}, set(), key)

    def test_a_country_without_a_ledger_gets_empty_lists(self):
        country = StateCountry("JAP")
        country.arrays.update(cwic_st_view_rows=[ONE], cwic_st_view_notes=[ONE])
        country.step("cwic_st_view_refresh")
        self.assertEqual((country.arrays["cwic_st_view_rows"], country.arrays["cwic_st_view_notes"]), ([], []))
        self.assertFalse(country.limit([("cwic_st_keeps_ledger", "=", "yes")]))
        self.assertFalse(country.limit([("cwic_st_keeps_fund", "=", "yes")]))

    def test_the_line_under_a_listing_speaks_of_its_own_exchange(self):
        def line(tag, day, slot, *steps):
            pair = Pair(tag, day)
            for step in steps:
                pair.do(step)
            pair.country.saved["cwic_stock_screen_slot"] = slot * ONE
            return self.texts.plain(pair.country, "CWIC_st_market_line")
        may = dt.date(1960, 5, 2)
        self.assertEqual(line("USA", may, 2), "Margin: 90% down, as the Board set it")
        self.assertEqual(line("USA", may, 2, "margin_easy"), "Margin: 70% down (the Board: 90%)")
        self.assertEqual(line("ENG", may, 3), "Stamp duty: 2.0% on a purchase")
        self.assertEqual(line("ENG", may, 3, "duty_none"), "Stamp duty: abolished")
        self.assertEqual(line("ENG", may, 1).strip(), "", "nothing is known of Tokyo")
        share = PACK.by_key["chrysler"].share
        self.assertEqual(line("USA", dt.date(1980, 6, 2), share, "take_chrysler"), "Its loans are guaranteed by the state")
        self.assertEqual(line("USA", dt.date(1980, 5, 1), share, "refuse_chrysler"), "It has been refused a guarantee")


class ThePack(unittest.TestCase):
    def test_the_pack_has_no_problems(self):
        self.assertEqual(sr.problems(DATA), [])

    def test_a_problem_is_found(self):
        broken = copy.deepcopy(DATA)
        entries = {entry["key"]: entry for entry in broken["entries"]}
        steps = {step["key"]: step for step in broken["steps"]}
        design = broken["design"]
        first = next(row for row in entries["leyland"]["pays"] if "source" in row)
        first["source"] = "nowhere"
        entries["lockheed"]["earns"][0]["quote"] = ""
        entries["rolls_royce"]["pays"][0]["value"] = 1.1234567
        entries["bp"]["name"] = "x" * (sr.NAME_MAX + 1)
        entries["bp"]["holding"].pop()
        entries["telecom"]["tranches"][0]["sums"][1]["after"] = 5
        entries["leyland"]["paying"] = "Each January the Treasury pays {much}."
        entries["bp"]["paying"] = "The Treasury pays {all}."
        entries["lifeboat"].pop("paying")
        entries["fund"]["renamed"].append({"from": "1960-01-01", "name": "Office"})
        steps["fund_newyork"]["record_words"] = "The record never did."
        entries["chrysler"].pop("share")
        entries["iet"]["rule"] = "tariff"
        entries["fund"]["modes"][1]["weights"]["nyse-basket"] = 0.9
        steps["take_lifeboat"]["text"]["desc"] = "It costs $5."
        steps["take_lifeboat"]["closes"] = "1970-01-01"
        steps["sell_leyland"]["record"] = "1988-08-13"
        steps["duty_none"]["arg"] = "half"
        steps["take_fund"]["line"] = "x" * (sr.LINE_MAX + 1)
        design["political_power"].pop("take_iet")
        design["effects"]["leyland"]["modifiers"]["war_support_factor"] = 0.1
        design["let_go"].pop("bp_floor")
        design["ends"].pop("lockheed")
        design["tree"]["take_leyland"] = "ENG_join_the_market"
        broken["tables"]["duty"][-1]["value"] = 0.4
        broken["rates"]["usd_per_gbp"].pop("1950")
        found = "\n".join(sr.problems(broken))
        for part in ("source 'nowhere' is not in the list of sources", "no quotation from the source", "a sum above zero with at most five decimals",
                     f"the name is longer than {sr.NAME_MAX} characters", "one line for each sale still to come", "the sums run from the day of the sale, one a year",
                     "entries.leyland.paying: a sentence with {all}", "entries.bp.paying: a sentence with {all}", "entries.lifeboat.paying: a sentence with {all}",
                     "entries.fund.renamed: out of order", "steps.fund_newyork.record_words: only for a step of the record",
                     "needs both the share it is called on and what is owed", "a rule names which rule it is", "weights are shares of the fund",
                     "steps.take_lifeboat: a character the text files cannot carry", "steps.take_lifeboat: its days are out of order",
                     "steps.sell_leyland: the record's day is not that of the sale", "steps.duty_none: no such mode", "steps.take_fund: title over",
                     "design.political_power does not list exactly these steps", "design.effects.leyland: no such entry, or a modifier this ledger may not use",
                     "design.let_go: nothing for bp_floor", "design.ends: no line for lockheed", "design.tree.take_leyland: no such step, or not a step of the tree",
                     "tables.duty: not the rates the market charges in London", "rates: one rate for every year"):
            self.assertIn(part, found)

    def test_the_tree_has_the_steps_a_sale_takes_with_it(self):
        tree = read(MOD / "common/scripted_effects/ENG_scripted_effects.txt")
        for effect in sr.TREE:
            self.assertRegex(tree, rf"(?m)^{effect} = \{{")

    def test_every_table_matches_the_pack(self):
        country = StateCountry("ENG")
        country.run("cwic_st_ensure")
        temp = country.temp

        def ask(name, *wanted, **inputs):
            for key, value in inputs.items():
                temp["cwic_st_" + key] = value * ONE
            country.run("cwic_st_" + name)
            return tuple(temp["cwic_st_" + key] for key in wanted)
        for entry in PACK.entries:
            self.assertEqual(ask("read_entry", "kind", "ends", slot=entry.slot), (entry.code * ONE, entry.ends * ONE), entry.key)
            for year in range(1948, 1999):
                self.assertEqual(ask("read_flow", "cost", "gain", slot=entry.slot, year=year), entry.flow(year), f"{entry.key} {year}")
                owes = next((amount for first, amount in reversed(entry.owed) if year >= first), 0)
                self.assertEqual(ask("read_owing", "owing", slot=entry.slot, year=year), (owes,), f"{entry.key} {year}")
        for year in range(1945, 2000):
            self.assertEqual(ask("read_duty_flow", "first", "later", "lost", year=year), PACK.duty_flow[min(max(year, sr.FIRST_YEAR), sr.LAST_YEAR)], year)
        for t in PACK.tranches:
            self.assertEqual(ask("read_tranche", "index", "final", "asset", "level", "slope", "less", tranche=t.id),
                             (t.index * ONE, t.last * ONE, t.asset * ONE, t.level, t.slope, t.less), t.key)
            for after in range(5):
                self.assertEqual(ask("read_sum", "sum", tranche=t.id, after=after), (t.sums.get(after, 0),), f"{t.key} after {after}")
        for step in PACK.steps:
            self.assertEqual(ask("read_step", "slot", "action", "arg", step=step.id), (step.slot * ONE, step.code * ONE, step.arg * ONE), step.key)
        for day in range(game_day(dt.date(1949, 1, 1)), game_day(dt.date(1995, 12, 31)), 29):
            country.market(day=day)
            self.assertEqual(ask("read_board", "board") + ask("read_law", "law"), (sr.in_table(PACK.board, day), sr.in_table(PACK.law, day)), day)


class Files(unittest.TestCase):
    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bs.drift(PACK), [])

    def test_line_ends_and_characters(self):
        for path in [*HAND_WRITTEN, *(path for path, _, _ in bs.outputs(PACK))]:
            data = path.read_bytes()
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""), f"{path.name}: every line ends CRLF")
            text = data.decode("utf-8-sig")
            self.assertEqual(data.startswith(b"\xef\xbb\xbf"), path.suffix == ".yml", f"{path.name}: only the text file has a mark")
            allowed = "\u00a7" if path.suffix == ".yml" else ""
            self.assertTrue(all(ch.isascii() or ch in allowed for ch in text), f"{path.name}: ASCII, and colour marks in the text file only")
            self.assertNotIn("$", text, path.name)

    def test_no_literal_has_more_than_five_decimals(self):
        for path in (ENGINE, bs.TABLES, bs.DECISIONS):
            for number in re.findall(r"-?\d+\.\d+", re.sub(r"#[^\n]*", "", read(path))):
                self.assertTrue(fp.decimals_ok(number), f"{path.name}: {number}")

    def test_every_not_holds_one_condition(self):
        scripts = [path for path in HAND_WRITTEN] + [path for path, _, _ in bs.outputs(PACK) if path.suffix == ".txt"]
        self.assertGreater(sum(read(path).count("NOT = {") for path in scripts), 40)
        self.assertEqual([line for path in scripts for line in crowded(parse(read(path)), path.name)], [])

    def test_loop_variables_are_lower_case(self):
        for path in (ENGINE, bs.TABLES):
            for name in re.findall(r"value = (\w+)\s", read(path)):
                self.assertEqual(name, name.lower(), path.name)

    def test_every_effect_and_trigger_called_is_defined_and_every_one_defined_is_called(self):
        mine = {name for path in (ENGINE, bs.TABLES, TRIGGER_FILE) for name, _, _ in parse(read(path))}
        everywhere = "\n".join(re.sub(r"#[^\n]*", "", read(path)) for folder in ("common", "events") for path in (MOD / folder).rglob("CWIC_*.txt"))
        called = set(re.findall(r"\b(cwic_st_\w+) = (?:yes|no)\b", everywhere))
        self.assertEqual(called - mine, set())
        self.assertEqual(mine - called, set())

    def test_every_text_key_the_files_use_is_written(self):
        keys = set(re.findall(r"^ ([\w.]+):0 ", read(bs.YML), flags=re.MULTILINE))
        used = set(re.findall(r"localization_key = (\w+)", read(bs.SLOC))) | set(re.findall(r'text = "(\w+)"', read(bs.GUI)))
        used |= set(re.findall(r"tooltip = (\w+)", read(bs.DECISIONS)))
        for name, rows in DECISIONS.items():
            used |= {name, name + "_desc"} | {key + tail for key, _, _ in rows for tail in ("", "_desc")}
        used.add(bs.MODIFIER)
        # What the stock screen and the event that closes an older campaign's book show of this module.
        for path in ("interface/CWIC_Stock_Market_Workbench.gui", "interface/CWIC_Stock_Market_Mainframe.gui", "interface/CWIC_Stock_Market_Screen.gui",
                     "events/CWIC_Stock_Market_Events.txt", "localisation/english/CWIC_Stock_Market_l_english.yml"):
            used |= set(re.findall(r"\b(CWIC_st_\w+)", read(MOD / path)))
        self.assertEqual(used - keys, set())
        self.assertEqual(keys - used, set())
        defined = {get(block, "name") for _, _, block in parse(read(bs.SLOC))}
        self.assertEqual(set(re.findall(r"\[(GetCWICSt\w+)\]", read(bs.YML))), defined, "every scripted text is defined, and none is idle")

    def test_the_decisions_stand_as_the_pack_says(self):
        self.assertEqual(list(DECISIONS), [bs.category(tag) for tag in DATA["ledgers"]])
        self.assertEqual(list(DECISION), [step.key for tag in DATA["ledgers"] for step in PACK.steps_of(tag)])
        for step in PACK.steps:
            block = DECISION[step.key]
            self.assertEqual(get(block, "allowed"), [("original_tag", "=", step.tag)])
            self.assertEqual(get(block, "cost"), str(step.cost) if step.cost else None, step.key)
            self.assertEqual(get(block, "ai_will_do"), [("factor", "=", "0")], "an AI follows the record's steps, not the list")
            self.assertEqual(get(block, "days_re_enable"), "180" if step.action == "steady" else None)
            effect = get(block, "complete_effect")
            self.assertEqual(get(effect, "custom_effect_tooltip"), f"CWIC_st_{step.key}_tt")
            self.assertEqual(get(effect, "hidden_effect")[-1], ("cwic_st_do", "=", "yes"))

    def test_the_modifier_carries_every_effect_and_only_documented_ones(self):
        modifier = get(parse(read(bs.MODIFIERS)), bs.MODIFIER)
        self.assertEqual({key: value for key, _, value in modifier if key not in ("icon", "enable")}, {token: "cwic_st_mod_" + token for token in sr.MODIFIERS})

    def test_each_ledger_fits_its_window(self):
        windows = {get(value, "name"): value for key, _, value in get(parse(read(bs.GUI)), "guiTypes") if key == "containerWindowType"}
        guis = get(parse(read(bs.SGUI)), "scripted_gui")
        categories = {name: value for name, _, value in parse(read(bs.CATEGORIES))}
        gfx = read(MOD / "interface" / "CWIC_Stock_Market_Header_Looks.gfx")
        self.assertEqual(len(windows), len(DATA["ledgers"]))
        for tag in DATA["ledgers"]:
            gui = get(guis, get(categories[bs.category(tag)], "scripted_gui"))
            window = windows[get(gui, "window_name")]
            height = int(get(get(window, "size"), "height"))
            every = [value for key, _, value in window if key == "instantTextBoxType"]
            boxes = {get(box, "name"): box for box in every}
            plain = [name for name in boxes if not re.search(r"_(mf|wb1|wb2)$", name)]
            entries = PACK.of(tag)
            self.assertEqual(len(plain), 1 + bs.LINES + 2 * len(entries) + 1 + sr.NOTES, tag)
            shown = {name for name, _, _ in get(gui, "triggers")}
            for name in plain:
                for look in ("", "_mf", "_wb1", "_wb2"):
                    self.assertIn(name + look + "_visible", shown)
                    self.assertEqual(get(boxes[name + look], "text"), get(boxes[name], "text"))

            def at(name):
                box = boxes[name]
                x, y = (int(get(get(box, "position"), axis)) for axis in "xy")
                return x, y, x + int(get(box, "maxWidth"))
            tops = sorted({at(name)[1] for name in plain})
            self.assertTrue(all(b - a >= 18 for a, b in zip(tops[1:], tops[2:])), "lines of 16-point text stand 18 apart")
            self.assertLessEqual(tops[-1] + 18, height)
            icons = {get(value, "name"): value for key, _, value in window if key == "iconType" and not get(value, "name").startswith("hdr_")}
            frames = {key: get(value, "frame") for key, _, value in get(gui, "properties")}
            self.assertEqual(set(frames), set(icons), "every picture has its frame and no frame is idle")
            for entry in entries:
                name, row = at(f"st_name_{entry.slot}"), at(f"st_row_{entry.slot}")
                self.assertEqual(name[1], row[1], "a row's cells share a line")
                self.assertLessEqual(name[2], row[0], "the name ends before the status")
                self.assertEqual(frames[f"st_icon_{entry.slot}"], f"cwic_st_ui_icon_{entry.slot}")
                if bs.pips(entry):
                    picture = icons[f"st_pips_{entry.slot}"]
                    self.assertEqual(get(picture, "spriteType"), f"GFX_cwic_hdr_pips_{len(entry.tranches)}")
                    self.assertLessEqual(row[2], int(get(get(picture, "position"), "x")), "the pips stand after the status")
            self.assertEqual(len(icons), len(entries) + sum(1 for entry in entries if bs.pips(entry)))
            for icon in icons.values():
                self.assertIn(f'name = "{get(icon, "spriteType")}"', gfx)

    def test_the_ledger_is_called_once_a_day_and_the_held_cash_is_kept(self):
        block = str(parse(read(ON_ACTIONS)))
        self.assertIn("cwic_st_pulse", block)
        self.assertIn("global.cwic_st_last_day", block)
        self.assertIn(bs.FLAG, read(MOD / "common" / "on_actions" / "CWIC_Finance_Cash_on_actions.txt"))


class FixtureCountry(StateCountry):
    """A country of the test mod. The other ledgers' countries are not here, so what is done in their scope is left out,
    except that an exchange is closed there or opened again."""

    def __init__(self, tag, day, effects):
        super().__init__(tag, day, effects)
        self.tag = tag

    def execute(self, block):
        rows = []
        for key, op, arg in block:
            if key in fs.HOSTS and arg[0][2] == "cwic_stock_exchange_closed":
                assert len(arg) == 1, "a host's scope that does more than close its exchange"
                (self.closed.add if arg[0][0] == "set_country_flag" else self.closed.discard)(self.tags[key])
            elif key in DATA["ledgers"]:
                rows += arg if key == self.tag else []
            else:
                rows.append((key, op, arg))
        super().execute(rows)


@lru_cache(maxsize=1)
def fixture_files():
    return fs.render()


@lru_cache(maxsize=1)
def fixture_effects():
    return as_blocks(fixture_files()["common/scripted_effects/zz_cwic_state_fixture_effects.txt"], "the fixture")


def three_days(tag, start, effects=EFFECTS, ai=True, held="3.25"):
    """The log of the test mod's three days for one country."""
    c = FixtureCountry(tag, start, {**effects, **fixture_effects()})
    c.trade_held, c.ai = fp.raw(held), ai
    c.saved.update({"grossdomesticproduct": fp.raw("28"), "display_income": fp.raw("0.9"), "currentMoney": fp.raw("12.5"), "global.cwic_stock_k": fp.raw("20")})
    if tag == "ENG":
        c.ideas = {"Privatisation_Level2"}
    for day, name in enumerate(("first", "second", "third")):
        c.date = start + dt.timedelta(day)
        c.market(day=game_day(c.date))
        c.saved["global.year"] = c.date.year * ONE
        c.step("cwic_st_pulse")
        if name == "first":
            before = {key: list(value) for key, value in c.arrays.items() if key.startswith("global.cwic_stock_")}
            kept = {key: c.saved[key] for key in (*fs.KEPT[:3], "global.cwic_stock_day", "global.cwic_stock_k", "global.cwic_st_k")}
        c.step("cwic_stfx_" + name)
        if name == "first":
            assert before == {key: value for key, value in c.arrays.items() if key in before}, "the courses leave the market as it was"
            assert kept == {key: c.saved[key] for key in kept}, "and the treasury"
    return c.logs


def one_log(logs):
    """The three countries' logs as one: a part of the run after another."""
    parts = [fs.read_log(log) for log in logs]
    return {key: [line for part in parts for line in part.get(key, [])] for key in {key for part in parts for key in part}}


class GameFixture(unittest.TestCase):
    """The test mod for the game, run here first."""

    def test_the_run_passes_its_own_check(self):
        for start in (START, dt.date(1980, 1, 1)):
            parts = one_log([three_days(tag, start, ai=tag != "USA") for tag in DATA["ledgers"]])
            report = fs.check(parts)
            self.assertEqual([row for row in report.rows if not row[1]], [], start)
            self.assertEqual(len(report.rows), 1 + 1 + 6 + sum(3 + len(fs.SCENES[tag]) for tag in DATA["ledgers"]) + 2 + 3 + 1)

    def test_a_wrong_line_a_missing_line_and_a_faulty_step_are_seen(self):
        log = three_days("USA", START)
        name = "guaranteed" if ("USA", "guaranteed") in fs.read_log(log) else "a_guarantee_called"

        def verdict(log):
            return {row[0]: row[1] for row in fs.check(one_log([log])).rows}[f"USA {name}"]
        self.assertTrue(verdict(log))
        first = log.index(f"CWIC_STFX;begin;USA;{name}")
        line = next(n for n in range(first, len(log)) if log[n].startswith("CWIC_STFX;ledger;sums;"))
        fields = log[line].split(";")
        wrong = ";".join([*fields[:3], fp.show(fp.raw(fields[3]) + 1, 5), *fields[4:]])
        self.assertFalse(verdict([*log[:line], wrong, *log[line + 1:]]), "one hundred-thousandth more")
        self.assertFalse(verdict([*log[:line], *log[line + 1:]]), "a line that is not there")
        faulty = planted("engine", "multiply = cwic_st_size_mark } }", "multiply = 0.4 } }")
        self.assertFalse(verdict(three_days("USA", START, faulty)), "a guarantee called too late")

    def test_each_day_has_its_stage_and_no_day_two(self):
        effect = get(get(get(parse(fixture_files()["common/on_actions/zz_cwic_state_fixture_on_actions.txt"]), "on_actions"), "on_daily"), "effect")
        ran = []

        class Day(StateCountry):
            def run(self, name):
                if name.startswith("cwic_stfx_"):
                    ran.append((self.saved["global.cwic_stock_day"] // ONE - 719000, name))
                else:
                    super().run(name)
        c = Day("USA", START, {f"cwic_stfx_{name}": [] for name in ("first", "second", "third")})
        c.saved["global.cwic_st_k"] = 20 * ONE
        for day, pulsed in ((719000, False), (719001, False), (719001, True), (719001, True), (719002, False), (719002, True), (719003, True), (719004, True), (719005, True)):
            c.market(day=day)
            if pulsed:
                c.flags.add(bs.FLAG)
                c.saved["global.cwic_st_last_day"] = c.saved["global.cwic_stock_day"]
            c.execute(effect)
        self.assertEqual(ran, [(1, "cwic_stfx_first"), (2, "cwic_stfx_second"), (3, "cwic_stfx_third")])
        other = Day("ENG", START, c.effects)
        ran.clear()
        other.saved.update({"global.cwic_st_k": 20 * ONE, "global.cwic_st_last_day": other.saved["global.cwic_stock_day"]})
        other.flags.add(bs.FLAG)
        other.execute(effect)
        self.assertEqual(ran, [], "one country keeps the fixture's days")

    def test_the_files_keep_the_games_rules(self):
        files = fixture_files()
        for name, text in files.items():
            self.assertTrue(text.isascii(), name)
            self.assertNotIn("$", text, name)
            if name.endswith(".txt"):
                body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
                self.assertEqual(body.count("{"), body.count("}"), name)
                self.assertEqual(list(crowded(parse(text), name)), [])
                self.assertEqual([number for number in re.findall(r"-?\d+\.\d+", body) if name.startswith("common/scripted") and not fp.decimals_ok(number)], [])
                for loop in re.findall(r"\tvalue = (\w+)\n", text):
                    self.assertEqual(loop, loop.lower(), name)
        ends = [int(end) for end in re.findall(r"end = (\d+)", files["common/scripted_effects/zz_cwic_state_fixture_effects.txt"])]
        self.assertLessEqual(max(ends), 1001, "a loop of the game goes no further")

    def test_the_tape_carries_every_move(self):
        for tag in DATA["ledgers"]:
            for name, numbers in fs.tapes_of(tag).items():
                self.assertEqual(len(numbers), 5 * (len(fs.courses(tag)[name].tape) + 1), name)
                self.assertTrue(all(isinstance(number, int) for number in numbers), name)
                self.assertLess(max(map(abs, numbers)), 2 ** 31 * ONE, name)

    def test_the_lifted_decisions_differ_in_their_dates_only(self):
        shipped, lifted = (bs.build_decisions(PACK, lift_dates=lift) for lift in (False, True))
        self.assertEqual(lifted, fixture_files()["common/decisions/" + bs.DECISIONS.name])

        def undated(text):
            return [line for line in text.splitlines() if not line.strip().startswith("date ")]
        self.assertEqual(undated(shipped), undated(lifted))
        self.assertNotIn(bs.DECISIONS.name, " ".join(fs.render(dates=True)), "--dates keeps the mod's own file")


if __name__ == "__main__":
    unittest.main()
