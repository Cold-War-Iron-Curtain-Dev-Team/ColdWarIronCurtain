"""Tests for the sponsor's ledger: the pack, the generated files, and the script against its reference twin.

The script is not imitated here: SponsorCountry runs the game files themselves through the offline interpreter
of the stock tools (content_harness.Country), in the game's fixed-point arithmetic, and every value it leaves
is compared with sponsor_reference.Ledger. The steps are tried twice: on the mod's own pack and files, and on
a pack made up for the purpose (made_up), whose tables are built here, so that every branch of the steps is
taken whatever the record happens to hold.
"""
import copy
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "Cold War Iron Curtain"
sys.path.insert(0, str(ROOT / "_tools" / "gui_preview"))
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
sys.path.insert(0, str(ROOT / "_tools" / "venture_capital"))

import build_sponsor as bs  # noqa: E402
import content_harness as ch  # noqa: E402
import fixedpoint as fp  # noqa: E402
import sponsor_fixture as fixture  # noqa: E402
import sponsor_reference as sr  # noqa: E402
import test_covert as tc  # noqa: E402  the ledger-table check and the icon rule
from guirender import get, parse  # noqa: E402

ONE = fp.SCALE
PACK = sr.load()
ENGINE = MOD / "common" / "scripted_effects" / "CWIC_Sponsor.txt"
ON_ACTIONS = MOD / "common" / "on_actions" / "CWIC_Sponsor_on_actions.txt"
HAND_WRITTEN = (ENGINE, ON_ACTIONS)
VC_ENGINE = MOD / "common" / "scripted_effects" / "CWIC_Venture_Capital_Engine.txt"
VC_CATALOG = MOD / "common" / "scripted_effects" / "CWIC_Venture_Capital_Catalog.txt"
SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "log", "add_tech_bonus")
CELLS = (*bs.ARRAYS, "seen")


def as_blocks(text, where, only=None):
    body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
    assert body.count("{") == body.count("}"), where
    found = {}
    for key, _, value in parse(text):
        assert key not in found, key
        if only is None or key in only:
            found[key] = value
    return found


def blocks(path, only=None):
    return as_blocks(path.read_text(encoding="utf-8-sig"), path, only)


# The hand-written steps, and the venture module's own steps they call, as they stand in its files.
HAND = {**blocks(ENGINE), **blocks(VC_ENGINE, only=("cwic_vc_credit_payout",)), **blocks(VC_CATALOG, only=("cwic_vc_read_k",))}
EFFECTS = {**HAND, **blocks(bs.TABLES)}


def made_up():
    """A pack for the tests: every kind of measure, three mandates, a year with nothing to lend, reports of every
    fate. Nothing in it is from the record."""
    def text(name):
        return {"title": name, "desc": f"{name}, for the tests."}

    def cited(**fields):
        return {**fields, "source": "t", "quote": "A line of the test source."}

    def design(value):
        return {"value": value, "basis": "design"}
    return {
        "version": 1,
        "sponsor": {"tag": "USA", "category": "Test Ledger", "category_desc": "A ledger for the tests.", "modifier": "Test Ledger",
                    "title": "TEST LEDGER"},
        "sources": {"t": {"title": "Test source", "url": "https://example.org/test"}},
        "design": {
            "counterfactual_note": "This step is not from the record.",
            "effects": {"lend": {"research_speed_factor": 0.01}, "order": {"production_speed_office_park_factor": 0.05},
                        "grant": {"research_speed_factor": 0.02, "production_speed_office_park_factor": 0.03}, "rule": {},
                        "second": {"research_speed_factor": 0.005}},
            "political_power": {"lend": 50, "order": 0, "grant": 25, "rule": 30, "second": 0},
            "mandate_power": {"lend": {"strict": 20}},
            "handover": {"orders": {"bonus": 0.5, "uses": 1, "category": {"order": "electronics"}}, "reports": {"bonus": 0.25, "uses": 2}},
        },
        "measures": [
            {"key": "lend", "slot": 0, "kind": "lending", "name": "First lending law", "enacted": cited(date="1950-03-01"),
             "yearly_usd_m": [cited(from_year=1951, value=10, basis="sourced"), {"from_year": 1953, "value": 25.5, "basis": "design"},
                              {"from_year": 1956, "value": 0, "basis": "design"}, {"from_year": 1957, "value": 40.12345, "basis": "design"}],
             "terms": {"repay_share": design(0.1), "interest": design(0.05), "floor_usd_m": design(2)},
             "modes": [{"key": "open", "name": "as enacted", "draw_factor": design(1), "loss_share": design(0.03), "from": "1950-03-01"},
                       {"key": "strict", "name": "under enforcement", "draw_factor": design(0.6), "loss_share": design(0.01),
                        "from": "1952-01-01", "record": "1954-06-01", "text": text("Enforce the law")},
                       {"key": "wide", "name": "with wider powers", "draw_factor": design(1.5), "loss_share": design(0.08),
                        "from": "1950-03-01", "record": None, "text": text("Widen the law")}],
             "end": {"from": "1950-03-01", "basis": "design", "record": None, "text": text("Wind up the first law")},
             "text": text("Pass the first lending law")},
            {"key": "order", "slot": 1, "kind": "orders", "name": "First orders", "contractor": "a test firm",
             "enacted": cited(date="1951-05-01"), "stages_usd_m": [design(3.3), design(4.4)],
             "delivered": cited(record="1954-02-01"), "text": text("Place the first orders")},
            {"key": "grant", "slot": 2, "kind": "grants", "name": "Research grants", "enacted": cited(date="1952-07-01"),
             "yearly_usd_m": [design_row(1953, 7.77), design_row(1955, 12.345)],
             "end": {"from": "1952-07-01", "basis": "sourced", "source": "t", "quote": "A line of the test source.", "record": "1958-01-01",
                     "text": text("End the grants")},
             "text": text("Pay research grants")},
            {"key": "rule", "slot": 3, "kind": "rule", "name": "A tax rule", "enacted": cited(date="1953-01-01"), "text": text("Change the tax rule")},
            {"key": "second", "slot": 4, "kind": "lending", "name": "Second lending law", "enacted": cited(date="1955-01-01"),
             "yearly_usd_m": [design_row(1956, 5)],
             # Its floor stands above what it has out in its first years: the floor is for a book that is running off.
             "terms": {"repay_share": design(0.2), "interest": design(0), "floor_usd_m": design(6)},
             "modes": [{"key": "only", "name": "as enacted", "draw_factor": design(1), "loss_share": design(0), "from": "1955-01-01"}],
             "text": text("Pass the second lending law")},
        ],
        "reports": [
            cited(key="early", slot=0, year=1949, name="An early firm", needs=[], category=None, line="A report from before the ledger."),
            cited(key="firm", slot=1, year=1951, name="A firm", needs=["lend"], category="hardware_tech", line="A firm is financed under the law."),
            cited(key="trouble", slot=2, year=1953, name="The programme", needs=["lend"], category=None, line="The companies are in trouble.",
                  **{"while": {"lend": "open"}}),
            cited(key="chips", slot=3, year=1954, name="A chip maker", needs=["order"], category="electronics", line="The orders make a chip maker."),
            cited(key="both", slot=4, year=1955, name="Two measures", needs=["grant", "rule"], category=None, line="Grants and the rule bear fruit."),
            cited(key="same", slot=5, year=1953, name="The rule", needs=["rule"], category="software_tech", line="The rule shows in its first year."),
            cited(key="free", slot=6, year=1952, name="No measure", needs=[], category=None, line="A line that rests on no measure."),
        ],
    }


def design_row(year, value):
    return {"from_year": year, "value": value, "basis": "design"}


MADE_UP = made_up()
MADE_UP_EFFECTS = {**HAND, **as_blocks(bs.build_tables(MADE_UP), "tables of the made-up pack")}


class SponsorCountry(ch.Country):
    """One country for the ledger's scripts. Stand-ins: the dynamic modifier is a switch, the log keeps its lines,
    and a research bonus is kept as (what handed it on, its slot, technology category)."""

    def __init__(self, pack, effects, money, k, year=1950):
        self.pack, self.effects = pack, effects
        self.temp, self.arrays, self.saved = {}, {}, {}
        self.logs, self.flags, self.global_flags = [], set(), set()
        self.ai, self.economy, self.rules = False, True, {}
        self.closed, self.refresh, self.tips = set(), [], []
        self.tags = {"USA": ONE}
        self.saved.update({"THIS.id": ONE, "currentMoney": money, "global.cwic_sp_k": k, "global.year": year * ONE})
        self.modifier, self.updates, self.bonuses = False, 0, []
        self.orders = {"CWIC_sp_handover_" + m.key: m for m in sr.measures(pack)}
        self.filed = {"CWIC_sp_bonus_" + r.key: r for r in sr.reports(pack)}

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in SPECIAL:
                ordinary.append(row)
                continue
            super().execute(ordinary)
            ordinary = []
            key, _, arg = row
            if key == "log":
                self.logs.append(re.sub(r"\[\?([\w.^]+)\|(\d)\]", lambda m: fp.show(self.value(m[1]), int(m[2])), arg))
            elif key == "force_update_dynamic_modifier":
                assert self.modifier, "updated a modifier the country does not have"
                self.updates += 1
            elif key == "add_tech_bonus":
                hand = self.pack["design"]["handover"]
                name = get(arg, "name")
                if name in self.orders:
                    design, slot, what = hand["orders"], self.temp["cwic_sp_slot"] // ONE, "order"
                    assert self.orders[name].slot == slot and self.orders[name].handover == get(arg, "category")
                else:
                    design, slot, what = hand["reports"], self.temp["cwic_sp_r"] // ONE, "report"
                    assert self.filed[name].slot == slot and self.filed[name].category == get(arg, "category")
                assert (get(arg, "bonus"), get(arg, "uses")) == (sr.literal(design["bonus"]), str(design["uses"]))
                self.bonuses.append((what, slot, get(arg, "category")))
            else:
                assert get(arg, "modifier") == bs.MODIFIER
                assert self.modifier == (key == "remove_dynamic_modifier"), "the modifier was put on or taken off twice"
                self.modifier = key == "add_dynamic_modifier"
        super().execute(ordinary)

    def condition(self, key, op, arg):
        if key == "has_dynamic_modifier":
            return self.modifier
        if key == "has_tech_bonus":
            return any(category == get(arg, "category") for _, _, category in self.bonuses)
        if key == "original_tag":
            return self.saved["THIS.id"] == self.tags[arg]
        return super().condition(key, op, arg)

    def step(self, name, **inputs):
        self.temp.clear()
        for key, value in inputs.items():
            self.temp["cwic_sp_" + key] = value * ONE
        self.run(name)


def k_of(year):
    """A money scale that changes every year and never lands on a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


class Pair:
    """The script and the twin, taken through the same steps."""

    def __init__(self, case, pack=None, effects=None, money="1000", k="20"):
        self.case, self.pack = case, PACK if pack is None else pack
        self.country = SponsorCountry(self.pack, EFFECTS if effects is None else effects, fp.raw(money), fp.raw(k))
        self.twin = sr.Ledger(self.pack, fp.raw(money))
        self.slot = {m.key: m.slot for m in self.twin.measures}
        self.report = {r.key: r.slot for r in self.twin.reports}
        self.k = fp.raw(k)
        self.updates = 0
        self.country.run("cwic_sp_seat")
        self.same("seat")

    def scale(self, k):
        self.k = self.country.saved["global.cwic_sp_k"] = k

    def money(self, text):
        self.country.saved["currentMoney"] = self.twin.money = fp.raw(text)

    def trade_held(self, text):
        """The cash the economy holds for trade bills: no payment may use it."""
        self.country.trade_held = self.twin.trade_held = fp.raw(text)

    def enact(self, key, year):
        slot = self.slot[key]
        self.country.step("cwic_sp_enact", slot=slot, enact_year=year)
        done = self.twin.enact(slot, year)
        self.same(f"enact {key} in {year}", changed=done)
        return done

    def mode(self, key, mode, year=1950):
        slot = self.slot[key]
        index = next(m.index for m in self.twin.measures[slot].modes if m.key == mode)
        self.country.step("cwic_sp_set_mode", slot=slot, new_mode=index, mode_year=year)
        done = self.twin.set_mode(slot, index)
        self.same(f"{key} under {mode}", changed=done)
        return done

    def end(self, key, year=1950):
        slot = self.slot[key]
        self.country.step("cwic_sp_end", slot=slot, end_year=year)
        done = self.twin.end(slot)
        self.same(f"wind up {key}", changed=done)
        return done

    def settle(self, year):
        self.country.step("cwic_sp_settle_year", year=year)
        self.twin.settle(year, self.k)
        self.same(f"settle {year}", changed=True)

    def same(self, where, changed=False):
        country, twin, case = self.country, self.twin, self.case
        saved = country.saved
        # The game reads a dynamic modifier's variables only when told to: every step that may change them says so.
        if changed and twin.in_force() > 0:
            case.assertGreater(country.updates, self.updates, f"{where}: the modifier is refreshed")
        self.updates = country.updates
        for name in CELLS:
            case.assertEqual(country.arrays["cwic_sp_" + name], getattr(twin, name), f"{where}: {name}")
        for name, value in (("cwic_sp_paid", twin.paid), ("cwic_sp_lent", twin.lent), ("cwic_sp_returned", twin.returned),
                            ("cwic_sp_lost", twin.lost), ("cwic_sp_missed", twin.missed), ("cwic_sp_bonuses", len(twin.bonuses) * ONE),
                            ("cwic_sp_in_force", twin.in_force() * ONE), ("cwic_sp_out_total", twin.out_total()),
                            ("cwic_sp_ui_granted", twin.paid - twin.lent), ("cwic_sp_y_year", twin.y_year),
                            ("cwic_sp_y_lent", twin.y_lent), ("cwic_sp_y_back", twin.y_back), ("cwic_sp_y_lost", twin.y_lost),
                            ("cwic_sp_y_paid", twin.y_paid), ("currentMoney", twin.money), ("cwic_vc_carry", twin.carry),
                            *((f"cwic_sp_last_{index}", value) for index, value in enumerate(twin.last))):
            case.assertEqual(saved.get(name, 0), value, f"{where}: {name}")
        case.assertEqual(country.bonuses, twin.bonuses, f"{where}: the research bonuses handed on")
        for token, value in twin.effects().items():
            case.assertEqual(saved.get("cwic_sp_mod_" + token, 0), value, f"{where}: {token}")
        case.assertEqual(country.modifier, twin.in_force() > 0, f"{where}: the modifier is on exactly while a measure is in force")
        case.assertTrue(0 <= twin.carry < ONE, f"{where}: the carry is a fraction of a thousandth")
        case.assertTrue(all(out >= 0 for out in twin.out), f"{where}: nothing is out below zero")
        for measure in twin.measures:
            for name in bs.ui_names(measure):
                case.assertEqual(saved[f"cwic_sp_ui_{name}_{measure.slot}"], getattr(twin, name)[measure.slot], f"{where}: ledger copy")
            case.assertEqual(saved[f"cwic_sp_ui_icon_{measure.slot}"], tc.icon_frame(twin, measure, ()) * ONE, f"{where}: status icon")
            if measure.stages:
                case.assertEqual(saved[f"cwic_sp_ui_pips_{measure.slot}"], twin.built[measure.slot] + ONE, f"{where}: pips")
        case.assertEqual(saved["cwic_sp_ui_next"], saved.get("global.year", 0) + ONE, f"{where}: next settlement")

    def course(self, scale=k_of):
        """The record's course, step by step, with a scale of its own for every year."""
        for step in sr.course_steps(self.pack):
            year = step[1] + 1 if step[0] == "settle" else step[-1]
            self.scale(scale(year))
            key = self.twin.measures[step[1]].key if step[0] != "settle" else None
            if step[0] == "settle":
                self.settle(step[1])
            elif step[0] == "enact":
                self.case.assertTrue(self.enact(key, step[2]))
            elif step[0] == "mode":
                self.case.assertTrue(self.mode(key, self.twin.measures[step[1]].modes[step[2]].key, step[3]))
            else:
                self.case.assertTrue(self.end(key, step[2]))


def made(case, **words):
    return Pair(case, MADE_UP, MADE_UP_EFFECTS, **words)


class MadeUp(unittest.TestCase):
    """The steps on the pack made up for the tests."""

    def test_the_made_up_pack_has_no_problems(self):
        self.assertEqual(sr.problems(MADE_UP), [])

    def test_a_new_ledger_is_empty_and_gives_nothing(self):
        pair = made(self)
        self.assertIn(bs.FLAG, pair.country.flags)
        self.assertFalse(pair.country.modifier)
        self.assertEqual(pair.country.arrays["cwic_sp_state"], [0] * 5)
        self.assertEqual(pair.country.arrays["cwic_sp_seen"], [0] * 7)
        self.assertEqual(pair.country.logs, [])

    def test_only_the_sponsor_keeps_a_ledger(self):
        country = SponsorCountry(MADE_UP, MADE_UP_EFFECTS, fp.raw("100"), fp.raw("20"))
        country.saved["THIS.id"] = 2 * ONE
        country.run("cwic_sp_seat")
        self.assertNotIn(bs.FLAG, country.flags)

    def test_enacting_moves_no_money_and_is_done_once(self):
        pair = made(self, money="5")
        self.assertTrue(pair.enact("lend", 1950))
        self.assertFalse(pair.enact("lend", 1951))
        self.assertEqual(pair.country.saved["currentMoney"], fp.raw("5"))
        self.assertEqual(pair.twin.since[0], 1950 * ONE)
        self.assertTrue(pair.country.modifier)
        self.assertEqual(pair.twin.effects()["research_speed_factor"], fp.raw("0.01"))
        self.assertEqual(len(pair.country.logs), 1)

    def test_the_year_of_the_measure_lends_nothing_and_the_next_lends_the_sum(self):
        pair = made(self)
        pair.enact("lend", 1951)
        pair.settle(1951)
        self.assertEqual((pair.twin.lent, pair.twin.out[0]), (0, 0), "a measure of 1951 lends nothing for 1951")
        pair.settle(1952)
        self.assertEqual((pair.twin.lent, pair.twin.out[0], pair.twin.y_lent), (10 * ONE, 10 * ONE, 10 * ONE))
        self.assertEqual(pair.twin.money, fp.raw("1000") - fp.raw("0.2"))

    def test_what_is_out_is_repaid_with_interest_and_written_off(self):
        pair = made(self)
        pair.enact("lend", 1950)
        pair.settle(1951)
        money = pair.twin.money
        pair.settle(1952)
        # Of the 10 out: 1 repaid, 0.5 interest, 0.3 written off; then 10 more lent.
        self.assertEqual(pair.twin.out[0], fp.raw("18.7"))
        self.assertEqual((pair.twin.returned, pair.twin.lost, pair.twin.y_back, pair.twin.y_lost),
                         (fp.raw("1.5"), fp.raw("0.3"), fp.raw("1.5"), fp.raw("0.3")))
        self.assertEqual(pair.twin.money, money + fp.raw("0.03") - fp.raw("0.2"))

    def test_a_mandate_changes_what_is_lent_and_what_is_lost(self):
        pair = made(self)
        pair.enact("lend", 1950)
        pair.settle(1951)
        self.assertTrue(pair.mode("lend", "strict", 1952))
        self.assertFalse(pair.mode("lend", "strict", 1952), "the same mandate twice changes nothing")
        pair.settle(1952)
        # Of the 10 out: 1 repaid and 0.1 written off; 6 lent.
        self.assertEqual((pair.twin.out[0], pair.twin.lost, pair.twin.y_lent), (fp.raw("14.9"), fp.raw("0.1"), 6 * ONE))
        self.assertTrue(pair.mode("lend", "wide", 1953))
        pair.settle(1953)
        self.assertEqual(pair.twin.y_lent, fp.raw("38.25"))
        self.assertEqual(pair.twin.y_lost, fp.multiply(fp.raw("14.9"), fp.raw("0.08")))

    def test_a_mandate_is_for_a_measure_in_force(self):
        pair = made(self)
        self.assertFalse(pair.mode("lend", "strict"))
        pair.enact("lend", 1950)
        pair.end("lend")
        self.assertFalse(pair.mode("lend", "strict"))
        self.assertEqual(pair.twin.mode[0], 0)

    def test_a_year_the_treasury_cannot_pay_nothing_is_lent(self):
        pair = made(self, money="0.1")
        pair.enact("lend", 1950)
        pair.settle(1951)
        self.assertEqual((pair.twin.unpaid[0], pair.twin.out[0], pair.twin.lent), (ONE, 0, 0))
        self.assertEqual(pair.twin.effects()["research_speed_factor"], 0, "unpaid, it gives nothing")
        pair.money("50")
        pair.settle(1952)
        self.assertEqual((pair.twin.unpaid[0], pair.twin.out[0]), (0, 10 * ONE))
        self.assertEqual(pair.twin.effects()["research_speed_factor"], fp.raw("0.01"))

    def test_a_year_free_cash_cannot_pay_nothing_is_lent(self):
        pair = made(self, money="50")
        pair.enact("lend", 1950)
        pair.trade_held("49.9")                         # the treasury holds 50; all but a tenth is set aside for trade bills
        pair.settle(1951)
        self.assertEqual((pair.twin.unpaid[0], pair.twin.out[0], pair.twin.lent), (ONE, 0, 0))
        self.assertEqual(pair.twin.money, fp.raw("50"), "the held cash is not lent")
        self.assertEqual(pair.twin.effects()["research_speed_factor"], 0, "unpaid, it gives nothing")
        pair.trade_held("49.8")                         # two tenths free: exactly the year's 10 million dollars
        pair.settle(1952)
        self.assertEqual((pair.twin.unpaid[0], pair.twin.out[0]), (0, 10 * ONE))
        self.assertEqual(pair.twin.money, fp.raw("49.8"), "the treasury is left with exactly the held cash")

    def test_a_year_with_nothing_to_lend_leaves_the_measure_paid(self):
        pair = made(self)
        pair.enact("lend", 1950)
        for year in range(1951, 1957):
            pair.settle(year)
        self.assertEqual(pair.twin.y_lent, 0, "the table lends nothing for 1956")
        self.assertEqual(pair.twin.unpaid[0], 0)
        pair.settle(1957)
        self.assertEqual(pair.twin.y_lent, fp.raw("40.12345"))

    def test_a_law_wound_up_runs_off_and_the_last_is_paid_back_whole(self):
        pair = made(self)
        pair.enact("lend", 1950)
        pair.settle(1951)
        pair.settle(1952)
        self.assertTrue(pair.end("lend", 1953))
        self.assertFalse(pair.country.modifier, "nothing else is in force")
        lent = pair.twin.lent
        years = 0
        while pair.twin.out[0] > 0:
            years += 1
            pair.settle(1952 + years)
            self.assertLess(years, 40)
        self.assertEqual(pair.twin.lent, lent, "nothing more is lent")
        self.assertGreater(years, 10)
        # Every dollar lent came back or was written off; interest came on top.
        self.assertGreater(pair.twin.returned + pair.twin.lost, lent)
        last = pair.country.logs[-1].split(";")
        self.assertEqual(last[1:5], ["settle", str(1952 + years), "-1", "0"])
        pair.settle(1953 + years)
        self.assertEqual(pair.twin.y_back, 0)

    def test_an_order_is_paid_in_stages_and_hands_its_bonus_on_with_the_last(self):
        pair = made(self)
        pair.enact("order", 1951)
        pair.settle(1951)
        self.assertEqual(pair.twin.built[1], 0)
        pair.settle(1952)
        self.assertEqual((pair.twin.built[1], pair.twin.served[1], pair.twin.y_paid), (ONE, 0, fp.raw("3.3")))
        self.assertEqual(pair.twin.effects()["production_speed_office_park_factor"], 0, "nothing before delivery")
        self.assertEqual(pair.twin.bonuses, [])
        pair.settle(1953)
        self.assertEqual((pair.twin.built[1], pair.twin.served[1]), (2 * ONE, 1954 * ONE))
        self.assertEqual(pair.twin.bonuses, [("order", 1, "electronics")])
        self.assertEqual(pair.twin.effects()["production_speed_office_park_factor"], fp.raw("0.05"))
        self.assertIn("CWIC_SPONSOR;deliver;1954;1", pair.country.logs)
        paid = pair.twin.paid
        pair.settle(1954)
        self.assertEqual(pair.twin.paid, paid, "a delivered order costs nothing more")
        self.assertEqual(len(pair.twin.bonuses), 2, "the report of 1954 rests on the order")

    def test_a_stage_the_treasury_cannot_pay_is_a_year_lost(self):
        pair = made(self, money="0.05")
        pair.enact("order", 1951)
        pair.settle(1952)
        self.assertEqual((pair.twin.built[1], pair.twin.unpaid[1]), (0, ONE))
        pair.money("5")
        pair.settle(1953)
        pair.settle(1954)
        self.assertEqual((pair.twin.built[1], pair.twin.served[1], pair.twin.unpaid[1]), (2 * ONE, 1955 * ONE, 0))
        self.assertEqual(pair.twin.seen[pair.report["chips"]], sr.SEEN_FILED * ONE, "by 1954 the order is paid again, and its report is filed")

    def test_grants_are_paid_by_the_year_and_stop_when_wound_up(self):
        pair = made(self)
        pair.enact("grant", 1952)
        pair.settle(1952)
        self.assertEqual(pair.twin.paid, 0)
        pair.settle(1953)
        pair.settle(1954)
        pair.settle(1955)
        self.assertEqual((pair.twin.paid, pair.twin.lent, pair.twin.y_paid), (fp.raw("27.885"), 0, fp.raw("12.345")))
        pair.money("0.001")
        pair.settle(1956)
        self.assertEqual(pair.twin.unpaid[2], ONE)
        self.assertEqual(pair.twin.effects(), dict.fromkeys(sr.MODIFIERS, 0))
        self.assertTrue(pair.country.modifier, "unpaid, it is still in force")
        self.assertTrue(pair.end("grant", 1957))
        pair.money("100")
        pair.settle(1957)
        self.assertEqual((pair.twin.paid, pair.twin.unpaid[2]), (fp.raw("27.885"), 0))

    def test_a_rule_moves_no_money(self):
        pair = made(self, money="0")
        pair.enact("rule", 1953)
        for year in range(1953, 1957):
            pair.settle(year)
        self.assertEqual((pair.twin.paid, pair.twin.money, pair.twin.carry), (0, 0, 0))

    def test_a_report_is_filed_only_in_its_year_and_only_if_its_measures_work(self):
        pair = made(self)
        seen = pair.twin.seen
        pair.enact("lend", 1950)
        pair.settle(1950)
        self.assertEqual(seen[pair.report["early"]], sr.SEEN_PAST * ONE, "dated before the ledger was kept")
        self.assertEqual(pair.twin.last, [0, 0, 0])
        pair.settle(1951)
        self.assertEqual(seen[pair.report["firm"]], sr.SEEN_FILED * ONE)
        self.assertEqual(pair.twin.bonuses, [("report", 1, "hardware_tech")])
        pair.settle(1952)
        self.assertEqual(seen[pair.report["free"]], sr.SEEN_FILED * ONE, "a report that rests on no measure is always filed")
        pair.enact("rule", 1953)
        pair.settle(1953)
        self.assertEqual((seen[pair.report["trouble"]], seen[pair.report["same"]]), (sr.SEEN_FILED * ONE, sr.SEEN_FILED * ONE))
        self.assertEqual(pair.twin.last, [(pair.report["same"] + 1) * ONE, (pair.report["trouble"] + 1) * ONE, (pair.report["free"] + 1) * ONE])
        pair.settle(1954)
        pair.settle(1955)
        self.assertEqual((seen[pair.report["chips"]], seen[pair.report["both"]]), (sr.SEEN_MISSED * ONE, sr.SEEN_MISSED * ONE))
        self.assertEqual(pair.twin.missed, 2 * ONE)
        self.assertEqual(len(pair.twin.bonuses), 2)
        logged = [line.split(";")[2:] for line in pair.country.logs if line.startswith("CWIC_SPONSOR;report;")]
        self.assertEqual(logged, [["1951", "1", "1"], ["1952", "6", "1"], ["1953", "2", "1"], ["1953", "5", "1"], ["1954", "3", "0"], ["1955", "4", "0"]])
        before = list(seen)
        pair.settle(1956)
        self.assertEqual(seen, before, "a report has one fate")

    def test_a_report_speaks_of_one_mandate(self):
        pair = made(self)
        pair.enact("lend", 1950)
        pair.mode("lend", "strict", 1952)
        for year in range(1950, 1954):
            pair.settle(year)
        self.assertEqual(pair.twin.seen[pair.report["trouble"]], sr.SEEN_MISSED * ONE)

    def test_a_report_of_an_unpaid_measure_is_missed(self):
        pair = made(self, money="0")
        pair.enact("lend", 1950)
        pair.settle(1950)
        pair.settle(1951)
        self.assertEqual(pair.twin.seen[pair.report["firm"]], sr.SEEN_MISSED * ONE)
        self.assertEqual(pair.twin.bonuses, [])

    def test_two_lending_laws_keep_their_own_books(self):
        pair = made(self)
        pair.enact("lend", 1950)
        pair.enact("second", 1955)
        for year in range(1950, 1960):
            pair.settle(year)
        self.assertGreater(pair.twin.out[0], 0)
        self.assertGreater(pair.twin.out[4], 0)
        self.assertEqual(pair.twin.out_total(), pair.twin.out[0] + pair.twin.out[4])
        self.assertEqual(pair.twin.lent - pair.twin.out_total(), pair.twin.lost + sum_repaid(pair))

    def test_the_course_of_the_record_step_by_step(self):
        pair = made(self)
        pair.course()
        steps = list(sr.course_steps(MADE_UP))
        self.assertIn(("mode", 0, 1, 1954), steps)
        self.assertIn(("end", 2, 1958), steps)
        self.assertEqual([m.key for m in pair.twin.measures if pair.twin.state[m.slot] == ONE], ["lend", "order", "rule", "second"])
        self.assertEqual(len(pair.country.logs), len(steps) + 1 + sum(1 for seen in pair.twin.seen if seen in (ONE, 2 * ONE)))
        self.assertEqual(len(pair.twin.bonuses), 4)

    def test_the_reference_course_is_the_same_course(self):
        pair = made(self, k="20")
        pair.course(scale=lambda year: fp.raw("20"))
        twin, lines = sr.historical_course(MADE_UP)
        for name in ("state", "since", "mode", "out", "seen", "paid", "lent", "returned", "lost", "money", "carry", "bonuses", "last"):
            self.assertEqual(getattr(twin, name), getattr(pair.twin, name), name)
        self.assertEqual(lines[-1][1:], (twin.in_force(), twin.out_total(), twin.lent, twin.returned, twin.lost, twin.paid - twin.lent,
                                         sum(1 for seen in twin.seen if seen == ONE), len(twin.bonuses)))

    def test_what_the_treasury_paid_and_got_is_what_the_ledger_says(self):
        k = fp.raw("17.31313")
        pair = made(self, k="17.31313")
        pair.course(scale=lambda year: k)
        twin = pair.twin
        # In thousandths: every sum times the scale, each cut to five decimals as the script cuts it, less the carry.
        self.assertGreater(twin.paid, 0)
        moved = (twin.money - fp.raw("1000")) * 1000 + twin.carry
        self.assertLess(abs(moved - fp.multiply(twin.returned - twin.paid, k)), 300, "apart only by the cuts of some two hundred sums")

    def test_a_ledger_kept_before_a_measure_or_report_was_added_grows_to_fit(self):
        pair = made(self)
        pair.enact("lend", 1950)
        for name in CELLS:
            pair.country.arrays["cwic_sp_" + name] = pair.country.arrays["cwic_sp_" + name][:1]
        pair.country.step("cwic_sp_settle_year", year=1949)
        self.assertEqual(len(pair.country.arrays["cwic_sp_state"]), 5)
        self.assertEqual(len(pair.country.arrays["cwic_sp_seen"]), 7)
        self.assertEqual(pair.country.arrays["cwic_sp_state"][0], ONE)

    def test_every_table_matches_the_pack(self):
        country = SponsorCountry(MADE_UP, MADE_UP_EFFECTS, 0, fp.raw("20"))
        country.run("cwic_sp_ensure")
        for measure in sr.measures(MADE_UP):
            country.temp["cwic_sp_slot"] = measure.slot * ONE
            country.run("cwic_sp_read_measure")
            self.assertEqual((country.temp["cwic_sp_kind"], country.temp["cwic_sp_stages"]), (measure.code * ONE, len(measure.stages) * ONE))
            for year in range(1948, 1962):
                country.temp["cwic_sp_year"] = year * ONE
                country.run("cwic_sp_read_flow")
                self.assertEqual(country.temp["cwic_sp_flow"], measure.flow(year), f"{measure.key} {year}")
            for index in range(len(measure.stages) + 1):
                country.arrays["cwic_sp_built"][measure.slot] = index * ONE
                country.run("cwic_sp_read_stage")
                self.assertEqual(country.temp["cwic_sp_stage_usd"], measure.stages[index] if index < len(measure.stages) else 0)
            for mode in measure.modes:
                country.arrays["cwic_sp_mode"][measure.slot] = mode.index * ONE
                country.run("cwic_sp_read_terms")
                self.assertEqual([country.temp["cwic_sp_" + name] for name in ("repay_share", "interest", "floor", "draw_factor", "loss_share")],
                                 [measure.repay_share, measure.interest, measure.floor, mode.draw_factor, mode.loss_share])
        country.temp["cwic_sp_slot"] = 3 * ONE
        country.run("cwic_sp_read_terms")
        self.assertEqual(country.temp["cwic_sp_repay_share"], 0, "a rule has no terms")
        for report in sr.reports(MADE_UP):
            country.temp["cwic_sp_r"] = report.slot * ONE
            country.run("cwic_sp_read_report")
            self.assertEqual(country.temp["cwic_sp_rep_year"], report.year * ONE)
            self.assertEqual(country.temp["cwic_sp_rep_met"], 0 if report.needs else ONE, "nothing is in force")


def sum_repaid(pair):
    """What was repaid of the sums lent, without the interest: the credits less the interest of every year."""
    twin = pair.twin
    return twin.lent - twin.out_total() - twin.lost


class MadeUpPack(unittest.TestCase):
    def test_a_problem_is_found(self):
        broken = copy.deepcopy(MADE_UP)
        by_key = {entry["key"]: entry for entry in broken["measures"]}
        by_key["lend"]["enacted"]["source"] = "nowhere"
        by_key["lend"]["text"]["desc"] = "Costs $5."
        by_key["lend"]["modes"][1]["loss_share"]["value"] = 0.95
        by_key["lend"]["modes"][0]["text"] = {"title": "x", "desc": "y"}
        by_key["order"]["stages_usd_m"] += [{"value": 0, "basis": "design"}, {"value": 1, "basis": "design"}]
        by_key["grant"]["yearly_usd_m"][0]["from_year"] = 1952
        by_key["rule"]["yearly_usd_m"] = [design_row(1954, 1)]
        by_key["second"]["yearly_usd_m"][0]["value"] = 1.1234567
        broken["design"]["effects"]["rule"] = {"stability_factor": 0.1}
        broken["design"]["handover"]["orders"]["category"]["order"] = "nuclear"
        broken["design"]["handover"]["reports"]["bonus"] = 0
        del broken["design"]["political_power"]["second"]
        broken["design"]["mandate_power"] = {"lend": {"open": 5, "wide": -1}, "rule": {"strict": 5}}
        reports = {entry["key"]: entry for entry in broken["reports"]}
        reports["firm"]["year"] = 1949
        reports["trouble"]["while"] = {"lend": "closed"}
        reports["chips"]["category"] = "rocketry"
        reports["both"]["needs"] = ["grant", "nothing"]
        reports["same"]["line"] = "x" * (sr.LINE_MAX + 1)
        del reports["free"]["source"]
        found = "\n".join(sr.problems(broken))
        for part in ("'nowhere' is not in the list of sources", "measures.lend.text.desc: a character the text files cannot carry",
                     "measures.lend.modes.strict: more is repaid and lost in a year than is out",
                     "measures.lend.modes.open: the first mode is the one the measure is enacted in",
                     "measures.order: a stage must cost something", "measures.order: 4 stages deliver in 1956, not within a year of the record",
                     "measures.grant: a yearly row starts before the first full year", "measures.rule: yearly sums are for lending and grants",
                     "measures.second: 1.1234567 has more than five decimals", "stability_factor is not a modifier this ledger may use",
                     "design.handover.orders: no category this ledger may use for order", "design.handover.reports: the bonus is a share of 1",
                     "design.political_power: no entry for second", "design.mandate_power.lend.open: a whole number",
                     "design.mandate_power.lend.wide: a whole number", "design.mandate_power.rule.strict: a whole number",
                     "reports.firm: dated before lend was enacted",
                     "reports.trouble: while lend is closed", "reports.chips: rocketry is not a category", "reports.both: needs nothing, which is no measure",
                     "reports.same: the line is longer", "reports.free: a report is from the record and needs its source"):
            self.assertIn(part, found)

    def test_the_decisions_of_the_made_up_pack(self):
        parsed = get(parse(bs.build_decisions(MADE_UP)), bs.CATEGORY)
        names = [name for name, _, _ in parsed]
        self.assertEqual(names, ["CWIC_sp_enact_lend", "CWIC_sp_mode_lend_strict", "CWIC_sp_mode_lend_wide", "CWIC_sp_end_lend",
                                 "CWIC_sp_enact_order", "CWIC_sp_enact_grant", "CWIC_sp_end_grant", "CWIC_sp_enact_rule", "CWIC_sp_enact_second"])
        self.assertEqual(get(get(parsed, "CWIC_sp_enact_lend"), "cost"), "50")
        self.assertIsNone(get(get(parsed, "CWIC_sp_enact_order"), "cost"))
        # A change of mandate costs what the pack sets for it, and nothing where it sets nothing.
        self.assertEqual(get(get(parsed, "CWIC_sp_mode_lend_strict"), "cost"), "20")
        self.assertIsNone(get(get(parsed, "CWIC_sp_mode_lend_wide"), "cost"))
        # The AI follows the record: the mandate of 1954 on its day, the wider one never; the grants end in 1958.
        self.assertIn("1954.5.31", str(get(get(parsed, "CWIC_sp_mode_lend_strict"), "ai_will_do")))
        self.assertEqual(get(get(parsed, "CWIC_sp_mode_lend_wide"), "ai_will_do"), [("factor", "=", "0")])
        self.assertEqual(get(get(parsed, "CWIC_sp_end_lend"), "ai_will_do"), [("factor", "=", "0")])
        self.assertIn("1957.12.31", str(get(get(parsed, "CWIC_sp_end_grant"), "ai_will_do")))

    def test_a_decision_does_what_the_step_does(self):
        parsed = get(parse(bs.build_decisions(MADE_UP)), bs.CATEGORY)
        pair = made(self)
        country, twin = pair.country, pair.twin
        country.saved["global.year"] = 1952 * ONE
        for name, step in (("CWIC_sp_enact_lend", lambda: twin.enact(0, 1952)), ("CWIC_sp_mode_lend_wide", lambda: twin.set_mode(0, 2)),
                           ("CWIC_sp_enact_grant", lambda: twin.enact(2, 1952)), ("CWIC_sp_end_grant", lambda: twin.end(2)),
                           ("CWIC_sp_end_lend", lambda: twin.end(0))):
            country.temp.clear()
            country.execute(get(get(parsed, name), "complete_effect"))
            self.assertTrue(step(), name)
            pair.same(name, changed=True)
            self.assertEqual(country.tips[-1], name + "_tt")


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
            self.assertNotIn("\t ", text.replace("\t\t", "\t"), path.name)

    def test_no_literal_has_more_than_five_decimals(self):
        for path in (ENGINE, bs.TABLES, bs.DECISIONS):
            for number in re.findall(r"-?\d+\.\d+", re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8"))):
                self.assertTrue(fp.decimals_ok(number), f"{path.name}: {number}")

    def test_every_not_holds_one_condition(self):
        # The game reads NOT = { a b } as "neither a nor b"; the offline interpreter reads it as "not both".
        # Seen in game on 2026-12-16: a report was filed although its measure was not in force. With one
        # condition inside, the two readings are the same.
        def crowded(rows, where):
            for key, _, value in rows:
                if isinstance(value, list):
                    if key.upper() == "NOT" and len(value) != 1:
                        yield f"{where}: NOT = {{ {' '.join(row[0] for row in value)} }}"
                    yield from crowded(value, where)

        scripts = [(path.name, path.read_text(encoding="utf-8-sig")) for path in HAND_WRITTEN]
        for pack, label in ((PACK, ""), (MADE_UP, " of the made-up pack")):
            scripts += [(path.name + label, content) for path, content, _ in bs.outputs(pack) if path.suffix == ".txt"]
        self.assertGreater(sum(text.count("NOT = {") for _, text in scripts), 20)
        self.assertEqual([line for name, text in scripts for line in crowded(parse(text), name)], [])

    def test_loop_variables_are_lower_case(self):
        for path in (ENGINE, bs.TABLES):
            for name in re.findall(r"value = (\w+)\s", path.read_text(encoding="utf-8")):
                self.assertEqual(name, name.lower(), path.name)

    def test_every_text_key_the_files_use_is_written(self):
        yml = bs.YML.read_text(encoding="utf-8-sig")
        keys = set(re.findall(r"^ ([\w.]+):0 ", yml, flags=re.MULTILINE))
        used = set(re.findall(r"localization_key = (\w+)", bs.SLOC.read_text(encoding="utf-8")))
        used |= set(re.findall(r'text = "(\w+)"', bs.GUI.read_text(encoding="utf-8")))
        used |= set(re.findall(r"tooltip = (\w+)", bs.DECISIONS.read_text(encoding="utf-8")))
        used |= set(re.findall(r"add_tech_bonus = \{ name = (\w+)", bs.TABLES.read_text(encoding="utf-8")))
        for name, _, _ in get(parse(bs.DECISIONS.read_text(encoding="utf-8")), bs.CATEGORY):
            used |= {name, name + "_desc"}
        used |= {bs.CATEGORY, bs.CATEGORY + "_desc", bs.MODIFIER}
        self.assertEqual(used - keys, set())
        self.assertEqual(keys - used, set())
        for name in re.findall(r"\[(GetCWICSP\w+)\]", yml):
            self.assertIn(f"name = {name}\n", bs.SLOC.read_text(encoding="utf-8"))

    def test_the_decisions_stand_as_the_pack_says(self):
        parsed = parse(bs.DECISIONS.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [bs.CATEGORY])
        decisions = get(parsed, bs.CATEGORY)
        wanted = 0
        for measure in sr.measures(PACK):
            enact = get(decisions, f"CWIC_sp_enact_{measure.key}")
            before = measure.day.fromordinal(measure.day.toordinal() - 1)
            self.assertIn(("date", ">", f"{before.year}.{before.month}.{before.day}"), get(enact, "visible"))
            self.assertIn(("check_variable", "=", [(f"cwic_sp_state^{measure.slot}", "=", "0")]), get(enact, "visible"))
            self.assertEqual(get(enact, "allowed"), [("original_tag", "=", sr.tag(PACK))])
            self.assertEqual(get(enact, "cost"), str(measure.cost) if measure.cost else None)
            hidden = get(get(enact, "complete_effect"), "hidden_effect")
            self.assertEqual(hidden[0], ("set_temp_variable", "=", [("cwic_sp_slot", "=", str(measure.slot))]))
            self.assertEqual(hidden[-1], ("cwic_sp_enact", "=", "yes"))
            wanted += 1 + len(measure.modes[1:]) + (1 if measure.end_day else 0)
            for mode in measure.modes[1:]:
                block = get(decisions, f"CWIC_sp_mode_{measure.key}_{mode.key}")
                hidden = get(get(block, "complete_effect"), "hidden_effect")
                self.assertIn(("set_temp_variable", "=", [("cwic_sp_new_mode", "=", str(mode.index))]), hidden)
                self.assertEqual(hidden[-1], ("cwic_sp_set_mode", "=", "yes"))
                self.assertEqual(get(block, "cost"), str(mode.cost) if mode.cost else None, mode.key)
                # The AI changes a mandate only where the record does.
                self.assertEqual(get(block, "ai_will_do") == [("factor", "=", "0")], mode.record is None, mode.key)
            if measure.end_day:
                block = get(decisions, f"CWIC_sp_end_{measure.key}")
                self.assertEqual(get(get(block, "complete_effect"), "hidden_effect")[-1], ("cwic_sp_end", "=", "yes"))
                self.assertEqual(get(block, "ai_will_do") == [("factor", "=", "0")], measure.end_record is None, measure.key)
        self.assertEqual(len(decisions), wanted)

    def test_the_modifier_carries_every_effect_and_only_documented_ones(self):
        modifier = get(parse(bs.MODIFIERS.read_text(encoding="utf-8")), bs.MODIFIER)
        carried = {key: value for key, _, value in modifier if key not in ("icon", "enable")}
        self.assertEqual(carried, {token: "cwic_sp_mod_" + token for token in sr.MODIFIERS})
        for effects in PACK["design"]["effects"].values():
            self.assertLessEqual(set(effects), set(sr.MODIFIERS))

    def test_the_ledger_fits_its_window(self):
        windows = [value for key, _, value in get(parse(bs.GUI.read_text(encoding="utf-8")), "guiTypes") if key == "containerWindowType"]
        self.assertEqual(len(windows), 1)
        window = windows[0]
        category = get(parse(bs.CATEGORIES.read_text(encoding="utf-8")), bs.CATEGORY)
        guis = get(parse(bs.SGUI.read_text(encoding="utf-8")), "scripted_gui")
        self.assertEqual(get(category, "scripted_gui"), bs.SCRIPTED_GUI)
        self.assertEqual(get(get(guis, bs.SCRIPTED_GUI), "window_name"), get(window, "name"))
        height = int(get(get(window, "size"), "height"))
        every = [value for key, _, value in window if key == "instantTextBoxType"]
        boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
        # the same texts again in each of the stock screen's looks, each shown by its own trigger
        shown = {name for name, _, _ in get(get(guis, bs.SCRIPTED_GUI), "triggers")}
        for look in ("mf", "wb1", "wb2"):
            styled = [box for box in every if get(box, "name").endswith("_" + look)]
            self.assertEqual(sorted(get(box, "text") for box in styled), sorted(get(box, "text") for box in boxes))
            self.assertTrue(all(get(box, "name") + "_visible" in shown for box in styled + boxes))
        tc.check_table(self, window, get(guis, bs.SCRIPTED_GUI), boxes, height, "CWIC_sp", sr.measures(PACK), bs.LINES,
                       meter=False, short="sp", extra=1 + sr.LATEST)

    def test_every_report_has_its_line_in_each_of_the_newest_rows(self):
        sloc = bs.SLOC.read_text(encoding="utf-8")
        for index in range(sr.LATEST):
            for report in sr.reports(PACK):
                self.assertIn(f"check_variable = {{ cwic_sp_last_{index} = {report.slot + 1} }} }} localization_key = CWIC_sp_report_{report.slot} }}", sloc)


class Record(unittest.TestCase):
    """The steps on the mod's own pack and files."""

    def test_the_course_of_the_record_step_by_step(self):
        pair = Pair(self)
        pair.course()
        twin = pair.twin
        self.assertEqual(twin.missed, 0, "on the record's course no report is missed")
        self.assertEqual([seen for seen in twin.seen if seen != sr.SEEN_FILED * ONE], [], "and every one is filed")
        self.assertTrue(all(unpaid == 0 for unpaid in twin.unpaid))

    def test_the_reference_course_is_the_same_course(self):
        pair = Pair(self, k="20")
        pair.course(scale=lambda year: fp.raw("20"))
        twin, _ = sr.historical_course(PACK)
        for name in ("state", "since", "mode", "out", "seen", "paid", "lent", "returned", "lost", "money", "carry", "bonuses", "last"):
            self.assertEqual(getattr(twin, name), getattr(pair.twin, name), name)

    def test_with_nothing_enacted_nothing_moves_and_every_report_that_rests_on_a_measure_is_missed(self):
        pair = Pair(self, money="3")
        for year in range(1949, max(report.year for report in pair.twin.reports) + 2):
            pair.settle(year)
        twin = pair.twin
        self.assertEqual((twin.paid, twin.money, twin.bonuses), (0, fp.raw("3"), []))
        self.assertFalse(pair.country.modifier)
        for report in twin.reports:
            self.assertEqual(twin.seen[report.slot], (sr.SEEN_MISSED if report.needs else sr.SEEN_FILED) * ONE, report.key)

    def test_every_decision_does_what_its_step_does(self):
        decisions = get(parse(bs.DECISIONS.read_text(encoding="utf-8")), bs.CATEGORY)
        pair = Pair(self)
        country, twin = pair.country, pair.twin
        country.saved["global.year"] = 1990 * ONE
        for measure in twin.measures:
            steps = [(f"CWIC_sp_enact_{measure.key}", lambda m=measure: twin.enact(m.slot, 1990))]
            steps += [(f"CWIC_sp_mode_{measure.key}_{mode.key}", lambda m=measure, mode=mode: twin.set_mode(m.slot, mode.index)) for mode in measure.modes[1:]]
            if measure.end_day:
                steps.append((f"CWIC_sp_end_{measure.key}", lambda m=measure: twin.end(m.slot)))
            for name, step in steps:
                country.temp.clear()
                country.execute(get(get(decisions, name), "complete_effect"))
                self.assertTrue(step(), name)
                pair.same(name, changed=True)
                self.assertEqual(country.tips[-1], name + "_tt")


class RealPack(unittest.TestCase):
    """The mod's own pack against what its sources say: sums, dates, and the fit of the values no source gives."""

    def measure(self, key):
        return next(entry for entry in PACK["measures"] if entry["key"] == key)

    def marks(self):
        """After each settled year on the record's course: what is out on the lending law, and all written off."""
        twin, marks = sr.Ledger(PACK, fp.raw("100000")), {}
        for step in sr.course_steps(PACK):
            if step[0] == "settle":
                twin.settle(step[1], fp.raw("20"))
                marks[step[1]] = (twin.out[0] / ONE, twin.lost / ONE)
            elif step[0] == "enact":
                twin.enact(step[1], step[2])
            elif step[0] == "mode":
                twin.set_mode(step[1], step[2])
            else:
                twin.end(step[1])
        return twin, marks

    def test_the_pack_has_no_problems(self):
        self.assertEqual(sr.problems(PACK), [])

    def test_a_law_is_dated_as_its_statute_says(self):
        months = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")

        def approved(quote):
            month, day, year = re.fullmatch(r"Approved (\w+) (\d+), (\d{4})\.", quote).groups()
            return f"{year}-{months.index(month) + 1:02d}-{int(day):02d}"
        dated = 0
        for entry in PACK["measures"]:
            quote = entry["enacted"]["quote"]
            if quote.startswith("Approved "):
                self.assertEqual(approved(quote), entry["enacted"]["date"], entry["key"])
                dated += 1
        self.assertEqual(dated, 5, "five of the measures are acts of Congress")
        amended = self.measure("sbic")["modes"][1]
        self.assertEqual(approved(amended["quote"]), amended["record"])
        self.assertEqual(amended["from"], amended["record"], "the mandate may be taken from the day the record takes it")

    def test_the_lending_sums_are_the_sources_figures(self):
        rows = {row["from_year"]: row for row in self.measure("sbic")["yearly_usd_m"]}
        # Debentures bought and loans granted to 1 June 1965, over the six and a half years from 1959.
        self.assertAlmostEqual((143.441195 + 125.11531) / 6.5, rows[1959]["value"], delta=0.05)
        self.assertIn("$143,441,195", rows[1959]["quote"])
        self.assertIn("$125,115,310", rows[1959]["quote"])
        self.assertEqual(rows[1966]["value"], 35 + 40)
        self.assertIn("$35 million", rows[1966]["quote"])
        self.assertIn("$40 million", rows[1966]["quote"])
        for year in range(1970, 1977):
            self.assertEqual(rows[year]["basis"], "sourced")
            self.assertIn(f"{rows[year]['value']} million dollars", rows[year]["note"], "the note gives the row as it was read")
        self.assertEqual(rows[1990]["value"], (77 + 91) / 2)
        self.assertEqual(rows[1994]["value"], 278)
        self.assertEqual(sorted(year for year, row in rows.items() if row["basis"] == "design"), [1967, 1977])
        self.assertTrue(all("note" in row for row in rows.values() if row["basis"] != "sourced"), "what is not in the source says why")
        rates = (7.23, 7.35, 7.00, 7.32, 8.12, 8.07, 7.55)
        self.assertAlmostEqual(sum(rates) / len(rates) / 100, self.measure("sbic")["terms"]["interest"]["value"], delta=0.0005)

    def test_the_lending_book_meets_the_records_reference_points(self):
        _, marks = self.marks()
        self.assertAlmostEqual(marks[1965][1], 18, delta=1, msg="about 18 million dollars expected lost in June 1966")
        self.assertAlmostEqual(marks[1975][0], 467, delta=467 * 0.02, msg="about 467 million out in March 1976")
        self.assertAlmostEqual(marks[1989][0], 1100, delta=1100 * 0.02, msg="about 1,100 million out in fiscal 1990")
        lost = marks[1996][1] - marks[1966][1]
        self.assertTrue(364.6 <= lost <= 364.6 + 122.7, f"{lost}: between the losses incurred to September 1996 and those expected")

    def test_the_orders_are_the_sources_sum_and_are_delivered_when_the_buying_ends(self):
        order = self.measure("ic_orders")
        stages = [row["value"] for row in order["stages_usd_m"]]
        self.assertAlmostEqual(sum(stages), 200000 * (20 + 30) / 2 / 1000000)
        self.assertTrue(all("200,000 units at $20-30 each" in row["quote"] for row in order["stages_usd_m"]))
        twin, _ = self.marks()
        self.assertEqual(twin.served[1], 1966 * ONE, "the last of three payments is made in January 1966, for 1965")
        self.assertEqual(order["delivered"]["record"][:4], "1965")
        self.assertEqual(twin.bonuses[0], ("order", 1, "electronics"))

    def test_the_grants_are_the_tables_rows(self):
        rows = self.measure("sbir")["yearly_usd_m"]
        self.assertEqual([row["from_year"] for row in rows], list(range(1983, 2010)))
        for row in rows:
            year, *_, total = row["quote"].split()
            self.assertEqual((year, float(total.replace(",", ""))), (f"FY{row['from_year']}", row["value"]))
        consortium = self.measure("sematech")
        self.assertAlmostEqual(consortium["yearly_usd_m"][0]["value"] * 9, 870, delta=0.1)
        self.assertIn("$870 million", consortium["yearly_usd_m"][0]["quote"])
        twin, _ = self.marks()
        self.assertEqual(twin.state[6], 2 * ONE, "the record winds the grants up")
        self.assertEqual(consortium["end"]["record"], "1996-09-30")

    def test_a_figure_in_a_reports_line_stands_in_its_quotation_or_its_note(self):
        for entry in PACK["reports"]:
            behind = entry["quote"] + " " + entry.get("note", "")
            for figure in re.findall(r"\d[\d,.]*\d|\d", entry["line"]):
                self.assertIn(figure, behind, f"{entry['key']}: {figure}")
            self.assertLessEqual(entry["year"], 1992, "the reports stay within the years the market's record covers")

    def test_what_the_reports_hand_on(self):
        twin, _ = self.marks()
        handed = [(what, twin.reports[slot].key if what == "report" else twin.measures[slot].key, category) for what, slot, category in twin.bonuses]
        self.assertEqual(handed, [("order", "ic_orders", "electronics"), ("report", "amdahl", "hardware_tech"), ("report", "sematech_1992", "electronics")])
        self.assertEqual(twin.missed, 0)

    def test_every_design_value_is_marked_and_carries_no_source(self):
        def walk(node):
            if isinstance(node, dict):
                if node.get("basis") == "design" and "value" in node:
                    yield node
                for value in node.values():
                    yield from walk(value)
            elif isinstance(node, list):
                for value in node:
                    yield from walk(value)
        found = list(walk(PACK["measures"]))
        self.assertEqual(len(found), 8, "two yearly sums, the repayment share and the floor, and each mandate's share lent and share lost")
        self.assertTrue(all("source" not in node for node in found))


class Pulse(unittest.TestCase):
    def country(self, year=1950):
        country = SponsorCountry(PACK, EFFECTS, fp.raw("100"), 0, year)
        country.saved.update({"global.cwic_stock_k": fp.raw("21.5"), "global.cwic_stock_week": 250 * ONE, "global.cwic_stock_day": 711000 * ONE})
        return country

    def test_the_first_day_seats_the_ledger_and_settles_nothing(self):
        country = self.country()
        country.run("cwic_sp_pulse")
        self.assertIn(bs.FLAG, country.flags)
        self.assertEqual(country.saved["global.cwic_sp_k"], fp.raw("21.5"))
        self.assertEqual(country.saved["global.cwic_sp_year"], 1950 * ONE)
        self.assertEqual(country.saved["global.cwic_sp_last_day"], 711000 * ONE)
        self.assertEqual(country.logs, [])

    def test_a_new_year_settles_the_year_that_ended_once(self):
        country = self.country()
        country.run("cwic_sp_pulse")
        country.temp.update({"cwic_sp_slot": 0, "cwic_sp_enact_year": 1950 * ONE})
        country.run("cwic_sp_enact")
        for _ in range(3):
            country.saved["global.cwic_stock_day"] += ONE
            country.temp.clear()
            country.run("cwic_sp_pulse")
        self.assertEqual(len(country.logs), 1, "the days of one year settle nothing")
        country.saved["global.year"] = 1951 * ONE
        for _ in range(3):
            country.saved["global.cwic_stock_day"] += ONE
            country.temp.clear()
            country.run("cwic_sp_pulse")
        self.assertEqual([line.split(";")[1:3] for line in country.logs if ";report;" not in line], [["enact", "1950"], ["settle", "1950"]])
        self.assertEqual(country.saved["cwic_sp_y_year"], 1950 * ONE)

    def test_the_hook_runs_the_pulse_once_a_day(self):
        hook = get(get(get(parse(ON_ACTIONS.read_text(encoding="utf-8")), "on_actions"), "on_daily"), "effect")
        limit = get(get(hook, "if"), "limit")
        # The game's date variable moves every hour (seen in game, 2026-12-16): the day is the market's day number.
        self.assertNotIn("global.date", ON_ACTIONS.read_text(encoding="utf-8").split("on_actions", 1)[1])
        self.assertIn(("check_variable", "=", [("global.cwic_stock_day", ">", "0")]), limit)
        self.assertIn(("NOT", "=", [("check_variable", "=", [("global.cwic_sp_last_day", "=", "global.cwic_stock_day")])]), limit)
        self.assertIn(("cwic_sp_pulse", "=", "yes"), get(hook, "if"))
        self.assertEqual(EFFECTS["cwic_sp_pulse"][0], ("set_variable", "=", [("global.cwic_sp_last_day", "=", "global.cwic_stock_day")]))


class GameFixture(unittest.TestCase):
    """The test mod for the game, run here first: its script through the interpreter, its log through its own check."""

    def run_fixture(self, spoil=None, day_after=True):
        import contextlib
        import io
        import tempfile
        files = fixture.render(PACK)
        country = SponsorCountry(PACK, EFFECTS, fp.raw("37.5"), fp.raw("23.4"), 1949)
        country.saved.update({"global.cwic_stock_k": fp.raw("23.4"), "global.cwic_stock_day": 711000 * ONE})
        country.effects = {**EFFECTS, **as_blocks(files["common/scripted_effects/zz_cwic_sponsor_fixture_effects.txt"], "the fixture's effects")}
        if spoil:
            country.effects[spoil] = []
        country.run("cwic_sp_seat")
        country.run("cwic_spfx_run")
        # The day after, as the hooks would call them: the ledger's own pulse, then the fixture's last line.
        country.saved["global.cwic_stock_day"] += ONE
        country.temp.clear()
        if day_after:
            country.run("cwic_sp_pulse")
        country.temp.clear()
        country.run("cwic_spfx_after")
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.log"
            log.write_text("".join(f"[12:00:00][effect.cpp:1]: {line}\n" for line in country.logs), encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = fixture.check(log)
        return country, passed, printed.getvalue()

    def test_the_fixture_passes_its_own_check_here(self):
        country, passed, printed = self.run_fixture()
        self.assertTrue(passed, printed)
        self.assertNotIn("FAIL", printed)
        self.assertIn(fixture.MARKER, country.logs)
        self.assertEqual(country.logs[-1], fixture.AFTER + ";1949;1949")
        # It leaves the country as it found it, with an empty ledger; only the pulse of the day after has been.
        self.assertEqual(country.saved["currentMoney"], fp.raw("37.5"))
        self.assertEqual(country.saved["global.cwic_sp_k"], fp.raw("23.4"))
        self.assertEqual(country.arrays["cwic_sp_state"], [0] * len(PACK["measures"]))
        self.assertEqual((country.saved["cwic_sp_paid"], country.saved["cwic_sp_returned"], country.saved["cwic_vc_carry"]), (0, 0, 0))
        self.assertFalse(country.modifier)

    def test_every_part_the_pack_allows_is_run(self):
        _, _, printed = self.run_fixture()
        kinds = {measure["kind"] for measure in PACK["measures"]}
        for name, kind in (("O", "orders"), ("A", None), ("B", "lending"), ("M", None), ("W", "lending")):
            self.assertEqual(f"PASS  {name}: " in printed, kind is None or kind in kinds, name)

    def test_the_check_fails_when_the_game_differs(self):
        for spoil in ("cwic_sp_credit", "cwic_sp_read_flow", "cwic_sp_file_reports"):
            _, passed, printed = self.run_fixture(spoil=spoil)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL", printed)

    def test_the_check_fails_when_the_day_after_brings_no_settlement(self):
        _, passed, printed = self.run_fixture(day_after=False)
        self.assertFalse(passed)
        self.assertEqual([line[:7] for line in printed.splitlines() if line.startswith("FAIL")], ["FAIL  T", "FAIL  T"], printed)

    def test_the_test_mod_lifts_the_dates_and_nothing_else(self):
        files = fixture.render(PACK)
        lifted = files["common/decisions/" + bs.DECISIONS.name]
        real = bs.build_decisions(PACK)
        self.assertEqual(re.sub(r"date > [\d.]+", "date > X", lifted), re.sub(r"date > [\d.]+", "date > X", real))
        self.assertEqual(set(re.findall(r"date > ([\d.]+)", lifted)), {"1949.1.1"})
        self.assertEqual(bs.DECISIONS.read_text(encoding="utf-8"), real, "the mod's own file keeps its dates")


if __name__ == "__main__":
    unittest.main()
