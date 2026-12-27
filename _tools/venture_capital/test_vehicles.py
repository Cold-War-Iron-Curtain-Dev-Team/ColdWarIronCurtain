"""Tests for the sponsored vehicles: the pack, the generated files, the script against its twin, and the hooks in
the venture module.

VehicleCountry runs the game files themselves (CWIC_Venture_Capital_Vehicles.txt and the generated tables)
through the offline interpreter of the stock tools in the game's fixed-point arithmetic, and every value they
leave is compared with vehicle_reference.Fund. Two stand-ins only: entering a stake into the module's position
arrays (cwic_vc_enter_fund_stake: it records the entry and its uid) and the module's hub-owner check (a set of
hubs that are the country's own). The hooks themselves run in test_campaign's fixture, in Hooks below.
The steps are tried on the mod's own pack and on one made up here, whose tables are built here, so that every
kind and branch is taken whatever the record holds.
"""
import copy
import datetime as dt
import json
import random
import re
import statistics
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "Cold War Iron Curtain"
sys.path.insert(0, str(ROOT / "_tools" / "gui_preview"))
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
sys.path.insert(0, str(ROOT / "_tools" / "venture_capital"))

import build_vehicles as bv  # noqa: E402
import content_harness as ch  # noqa: E402
import fixedpoint as fp  # noqa: E402
import sponsor_reference as sr  # noqa: E402
import test_campaign as campaign  # noqa: E402
import test_covert as tc  # noqa: E402
import vc_reference as vcr  # noqa: E402
import vehicle_reference as vr  # noqa: E402
import vehicle_runs as runs  # noqa: E402
from guirender import get, parse  # noqa: E402

ONE = fp.SCALE
PACK = vr.load()
# The game's own English text, where a copy of the game is at hand (the isolated run copy, then the usual install).
GAME_TEXT = [Path(p) / "localisation" / "english" for p in
             ("G:/cwic-hoi4-probe/engine", "C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV")]
FX = MOD / "common" / "scripted_effects"
STEPS = FX / "CWIC_Venture_Capital_Vehicles.txt"
SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier",
           "cwic_vc_enter_fund_stake", "cwic_vc_check_hub_owner")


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


HAND = {**blocks(STEPS), **blocks(FX / "CWIC_Venture_Capital_Engine.txt", only=("cwic_vc_credit_payout",)),
        **blocks(FX / "CWIC_Venture_Capital_Catalog.txt", only=("cwic_vc_read_k",))}
EFFECTS = {**HAND, **blocks(bv.TABLES)}


def made_up():
    """A pack for the tests: one vehicle of each kind, a yearly sum that changes, an effect of each size. Nothing
    in it is from the record."""
    def cited(**fields):
        return {**fields, "source": "t", "quote": "A line of the test source."}

    def design(value):
        return {"value": value, "basis": "design"}

    def text(name):
        return {"title": name, "desc": f"{name}, for the tests."}
    pack = copy.deepcopy(PACK)
    pack["sources"]["t"] = {"title": "Test source", "url": "https://example.org/test"}
    pack["design"]["effects"] = {"lic": {"research_speed_factor": 0.005}, "part": {}, "guar": {"research_speed_factor": 0.02},
                                 "body": {"research_speed_factor": 0.01}, "once": {}}
    pack["design"]["political_power"] = {"part": 10, "guar": 0, "body": 30, "once": 5}
    pack["design"]["top_up"] = {"step": 0.37, "max": 1.9, "basis": "design"}
    pack["design"]["buyout"] = {"interest": 0.06123, "basis": "design"}
    pack["design"]["commitment"] = {"years": 3, "basis": "design"}
    # The floor of a vehicle's cash ceiling: above the guaranteed fund's yearly 9.9, below every other vehicle's sum.
    pack["design"]["call"] = {"floor_usd_m": 12.3, "basis": "design"}
    pack["vehicles"] = [
        {"key": "lic", "slot": 0, "tag": "USA", "kind": "licensed", "name": "Licensed companies", "short": "Licensed", "enacted": cited(date="1955-03-01"),
         "match": design(1.77777), "yearly_usd_m": [design(7.5) | {"from_year": 1956}, design(11.12345) | {"from_year": 1959}],
         "text": text("License the companies")},
        {"key": "part", "slot": 1, "tag": "USA", "kind": "partner", "name": "A partner fund", "enacted": cited(date="1956-01-01"),
         "record": "1957-01-01", "state_share": design(0.31337), "match": design(2.2), "buyout": design(3),
         "yearly_usd_m": [design(4.4) | {"from_year": 1957}, design(0) | {"from_year": 1961}], "text": text("Join a partner fund")},
        {"key": "guar", "slot": 2, "tag": "USA", "kind": "guarantee", "name": "A guaranteed fund", "short": "Guaranteed", "enacted": cited(date="1956-06-01"),
         "guarantee_share": design(0.45), "yearly_usd_m": [design(9.9) | {"from_year": 1957}], "text": text("Guarantee a fund")},
        {"key": "body", "slot": 3, "tag": "USA", "kind": "state_body", "name": "A state body", "enacted": cited(date="1957-02-02"),
         "record": "1957-02-02", "yearly_usd_m": [design(13.3) | {"from_year": 1958}],
         "end": {"from": "1960-01-01", "record": None, "text": text("Wind down the body")}, "text": text("Set up the body")},
        {"key": "once", "slot": 4, "tag": "USA", "kind": "partner", "name": "A fund paid once", "short": "Paid once", "enacted": cited(date="1956-05-05"),
         "state_share": design(0.25), "match": design(3), "commitment": design(21.54321), "text": text("Commit to a fund")},
    ]
    return pack


MADE_UP = made_up()
MADE_UP_EFFECTS = {**HAND, **as_blocks(bv.build_tables(MADE_UP), "tables of the made-up pack")}


def get_text(parsed, name):
    """The rows of a defined text as (trigger or [], key), in order."""
    for key, _, block in parsed:
        if key == "defined_text" and get(block, "name") == name:
            return [(get(row, "trigger", []), get(row, "localization_key")) for k, _, row in block if k == "text"]
    raise KeyError(name)


class VehicleCountry(ch.Country):
    """One country for the vehicles' scripts. Stand-ins: the dynamic modifier is a switch; entering a stake
    records (vehicle, uid, cost) and puts the uid among the country's positions; a hub is the country's own when
    it is in self.home."""

    def __init__(self, pack, effects, money, k, tag="USA"):
        self.pack, self.effects = pack, effects
        self.temp, self.arrays, self.saved = {}, {}, {}
        self.logs, self.flags, self.global_flags = [], set(), set()
        self.ai, self.economy, self.rules = False, True, {}
        self.closed, self.refresh, self.tips = set(), [], []
        self.tags = {"USA": ONE, "ENG": 2 * ONE}
        for entry in pack["vehicles"]:                  # every host has an id of its own
            self.tags.setdefault(entry["tag"], (len(self.tags) + 1) * ONE)
        self.saved.update({"THIS.id": self.tags[tag], "currentMoney": money, "global.cwic_stock_k": k,
                           "global.cwic_fv_k": k, "global.year": 1950 * ONE, "global.cwic_stock_week": 100 * ONE})
        self.modifier, self.updates = False, 0
        self.entered, self.home = [], set()
        self.arrays.update({"cwic_vc_pos_uid": [], "cwic_vc_record_uid": []})

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in SPECIAL:
                ordinary.append(row)
                continue
            super().execute(ordinary)
            ordinary = []
            key, _, arg = row
            if key == "cwic_vc_enter_fund_stake":
                slot = self.value("cwic_vc_slot") // ONE
                uid = self.arrays["global.cwic_vc_deal_uid"][slot]
                self.entered.append((self.value("cwic_vc_via") // ONE - 1, uid // ONE, self.value("cwic_vc_fund_cost")))
                self.arrays["cwic_vc_pos_uid"].append(uid)
            elif key == "cwic_vc_check_hub_owner":
                self.temp["cwic_vc_hub_is_mine"] = ONE if self.value("cwic_vc_hub_idx") // ONE in self.home else 0
            elif key == "force_update_dynamic_modifier":
                assert self.modifier, "updated a modifier the country does not have"
                self.updates += 1
            else:
                assert get(arg, "modifier") == bv.MODIFIER
                assert self.modifier == (key == "remove_dynamic_modifier"), "the modifier was put on or taken off twice"
                self.modifier = key == "add_dynamic_modifier"
        super().execute(ordinary)

    def condition(self, key, op, arg):
        if key == "has_dynamic_modifier":
            return self.modifier
        if key == "original_tag":
            return self.saved["THIS.id"] == self.tags[arg]
        if key == "is_in_array":
            return self.value(get(arg, "value")) in self.arrays.get(get(arg, "array"), [])
        return super().condition(key, op, arg)

    def step(self, name, raw=None, **inputs):
        """inputs: whole numbers, named without the cwic_fv_ prefix; raw: values already in hundred-thousandths."""
        self.temp.clear()
        for key, value in inputs.items():
            self.temp["cwic_fv_" + key] = value * ONE
        self.temp.update(raw or {})
        self.run(name)

    def board(self, deals):
        """Put deals on the module's board, as the module keeps it."""
        for name in ("uid", "id", "hub", "sector", "tag", "stage", "quality", "signal", "bubble", "usd", "until"):
            self.arrays["global.cwic_vc_deal_" + name] = []
        for d in deals:
            for name, value in (("uid", d.uid * ONE), ("id", d.uid * ONE), ("hub", d.hub * ONE), ("sector", d.sector * ONE),
                                ("tag", d.tag * ONE), ("stage", d.stage * ONE), ("quality", 2 * ONE), ("signal", d.signal),
                                ("bubble", 0), ("usd", d.usd), ("until", d.until * ONE)):
                self.arrays["global.cwic_vc_deal_" + name].append(value)
        hubs = 1 + max([d.hub for d in deals] + [0])
        self.arrays["global.cwic_vc_hub_open"] = [ONE] * hubs
        for d in deals:
            if not d.open_hub:
                self.arrays["global.cwic_vc_hub_open"][d.hub] = 0
        self.home = {d.hub for d in deals if d.mine}


def k_of(year):
    """A money scale that changes every year and never lands on a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


class Pair:
    """The script and the twin, taken through the same steps."""

    def __init__(self, case, pack=None, effects=None, money="5000", k="20", tag="USA"):
        self.case, self.pack = case, PACK if pack is None else pack
        self.country = VehicleCountry(self.pack, EFFECTS if effects is None else effects, fp.raw(money), fp.raw(k), tag)
        self.twin = vr.Fund(self.pack, fp.raw(money))
        self.slot = {v.key: v.slot for v in self.twin.vehicles}
        self.k = fp.raw(k)
        self.updates = 0
        self.week = 100
        self.country.run("cwic_fv_seat")
        self.case.assertIn(bv.FLAG, self.country.flags)
        self.same("seated")

    def scale(self, k):
        self.k = self.country.saved["global.cwic_stock_k"] = self.country.saved["global.cwic_fv_k"] = k

    def money(self, text):
        self.country.saved["currentMoney"] = self.twin.money = fp.raw(text)

    def trade_held(self, text):
        """The cash the economy holds for trade bills: no payment may use it."""
        self.country.trade_held = self.twin.trade_held = fp.raw(text)

    def year(self, year):
        self.country.saved["global.year"] = year * ONE

    def enact(self, key, year):
        slot = self.slot[key]
        before = self.country.arrays["cwic_fv_state"][slot]
        self.country.step("cwic_fv_enact", s=slot, enact_year=year)
        done = self.twin.enact(slot, year)
        self.case.assertEqual(done, before == 0)
        self.same(f"enact {key} in {year}", changed=done)
        return done

    def wind_down(self, key):
        slot = self.slot[key]
        self.country.step("cwic_fv_wind_down", s=slot)
        done = self.twin.wind_down(slot)
        self.same(f"wind down {key}", changed=done)
        return done

    def top_up(self, key):
        slot = self.slot[key]
        self.country.step("cwic_fv_top_up", s=slot)
        done = self.twin.top_up(slot)
        self.same(f"top up {key}", changed=done)
        return done

    def mandate(self, key, year, stage=0, sec_a=0, sec_b=0, abroad=0):
        slot = self.slot[key]
        self.country.step("cwic_fv_set_mandate", s=slot, year=year, new_stage=stage, new_sec_a=sec_a, new_sec_b=sec_b, new_abroad=abroad)
        done = self.twin.set_mandate(slot, year, stage, sec_a, sec_b, abroad)
        self.case.assertEqual(self.country.temp["cwic_fv_set_ok"], ONE if done else 0)
        self.same(f"mandate of {key} in {year}")
        return done

    def settle(self, year, lent="0"):
        """Settle year; lent: million dollars the sponsor's ledger lent that year (cwic_sp_y_lent)."""
        saved = self.country.saved
        saved["cwic_sp_y_year"], saved["cwic_sp_y_lent"] = year * ONE, fp.raw(lent)
        self.country.step("cwic_fv_settle_year", year=year)
        self.country.run("cwic_fv_sync")            # as the pulse does after each country's settlement
        self.twin.settle(year, self.k, fp.multiply(fp.raw(lent), self.k))
        self.same(f"settle {year}", changed=True)

    def pick(self, deals, week=None):
        self.week = self.week if week is None else week
        self.country.saved["global.cwic_stock_week"] = self.week * ONE
        self.country.board(deals)
        self.country.entered = []
        self.country.temp.clear()
        self.country.run("cwic_fv_pick_quarter")
        held = {u // ONE for u in self.country.arrays["cwic_vc_record_uid"]} | {e[1] for e in self.twin.picked}
        entered = self.twin.pick(deals, self.k, self.week, held)
        self.case.assertEqual(self.country.entered, entered, "the stakes entered, in order")
        self.same("picks")
        return entered

    def close(self, key, payout, cost):
        slot = self.slot[key]
        self.country.step("cwic_fv_close_stake", s=slot, raw={"cwic_fv_cost": cost, "cwic_vc_payout_th": payout})
        self.case.assertEqual(self.country.temp["cwic_vc_payout_th"], payout, "the payout is left as it was given")
        self.country.run("cwic_fv_sync")
        self.twin.close(slot, payout, cost)
        self.same(f"close a stake of {key}", changed=True)

    def buy_out(self, key, year):
        slot = self.slot[key]
        self.country.step("cwic_fv_buy_out", s=slot, year=year)
        done = self.twin.buy_out(slot, year)
        self.same(f"buy-out of {key} in {year}", changed=done)
        return done

    def same(self, where, changed=False):
        country, twin, case = self.country, self.twin, self.case
        saved = country.saved
        in_force = sum(1 for s in twin.state if s == ONE)
        for cell in vr.Fund.CELLS:
            case.assertEqual(country.arrays["cwic_fv_" + cell], getattr(twin, cell), f"{where}: {cell}")
        if changed and in_force:
            case.assertGreater(country.updates, self.updates, f"{where}: the modifier is refreshed")
        self.updates = country.updates
        case.assertEqual(saved.get("currentMoney", 0), twin.money, f"{where}: treasury")
        case.assertEqual(saved.get("cwic_vc_carry", 0), twin.carry, f"{where}: carry")
        case.assertTrue(0 <= twin.carry < ONE, f"{where}: the carry is a fraction of a thousandth")
        case.assertTrue(all(c >= 0 for c in twin.cash), f"{where}: no vehicle holds less than nothing")
        case.assertEqual(country.modifier, in_force > 0, f"{where}: the modifier is on exactly while a vehicle is in force")
        if not saved.get("cwic_fv_ui_next"):
            return            # not summed yet: nothing was enacted
        case.assertEqual(saved["cwic_fv_in_force"], in_force * ONE, f"{where}: in force")
        effects = {}
        for v in twin.vehicles:
            if twin.state[v.slot] == ONE:
                for token, value in self.pack["design"]["effects"].get(v.key, {}).items():
                    effects[token] = fp.add(effects.get(token, 0), vr.raw(value))
        for token in bv.effects(self.pack):
            case.assertEqual(saved["cwic_fv_mod_" + token], effects.get(token, 0), f"{where}: {token}")
        k = country.temp.get("cwic_vc_k", self.k)
        case.assertEqual(saved["cwic_fv_ui_paid"], fp.divide(sum(twin.paid), k), f"{where}: paid in, shown")
        case.assertEqual(saved["cwic_fv_ui_back"], fp.divide(sum(twin.back), k), f"{where}: got back, shown")
        case.assertEqual(saved["cwic_fv_ui_stakes"], sum(twin.count), f"{where}: stakes, shown")
        for v in twin.vehicles:
            s = v.slot
            state = twin.state[s] // ONE
            icon = 6 if state == 2 else 1 if state == 0 else 4 if state == 1 and twin.unpaid[s] == ONE else 2
            case.assertEqual(saved[f"cwic_fv_ui_icon_{s}"], icon * ONE, f"{where}: status icon of {v.key}")
            case.assertEqual(saved[f"cwic_fv_ui_cash_{s}"], fp.divide(twin.cash[s], k), f"{where}: cash of {v.key}, shown")


def deal(uid, stage=2, sector=0, hub=0, signal="2", usd="1.5", **more):
    return vr.Deal(uid, stage, sector, hub, signal, usd, **more)


def made(case, **words):
    return Pair(case, MADE_UP, MADE_UP_EFFECTS, **words)


# --------------------------------------------------------------------------------------------- the pack and files
class PackAndFiles(unittest.TestCase):
    def test_the_packs_have_no_problems(self):
        self.assertEqual(vr.problems(PACK), [])
        self.assertEqual(vr.problems(MADE_UP), [])
        self.assertEqual(vr.vintage_problems(), [])

    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bv.drift(PACK), [])

    def test_every_not_holds_one_condition(self):
        # The game reads NOT = { a b } as "neither": every NOT in these files holds one condition only.
        paths = [STEPS] + [path for path, _, _ in bv.outputs(PACK) if path.suffix == ".txt"]
        for path in paths:
            def walk(block, where):
                for key, _, value in block:
                    if isinstance(value, list):
                        if key == "NOT":
                            self.assertEqual(len(value), 1, f"{where}: NOT with {len(value)} conditions")
                        walk(value, where)
            walk(parse(path.read_text(encoding="utf-8-sig")), path.name)

    def test_loop_variables_are_lower_case(self):
        for path in (STEPS, bv.TABLES):
            for name in re.findall(r"value = (\S+)", path.read_text(encoding="utf-8")):
                if name.startswith("cwic_") or name.isidentifier():
                    self.assertEqual(name, name.lower(), f"{path.name}: {name}")

    def test_each_hosts_header_is_a_table_of_its_own_vehicles(self):
        windows = {get(value, "name"): value for key, _, value in get(parse(bv.GUI.read_text(encoding="utf-8")), "guiTypes")
                   if key == "containerWindowType"}
        categories = parse(bv.CATEGORIES.read_text(encoding="utf-8"))
        guis = get(parse(bv.SGUI.read_text(encoding="utf-8")), "scripted_gui")
        hosts = bv.hosts(PACK)
        own = [v.tag for v in vr.vehicles(PACK) if not v.sponsor]
        self.assertEqual([tag for tag, _ in hosts], sorted(set(own), key=own.index), "every host with a decision of its own, in the pack's order")
        self.assertNotIn("USA", [tag for tag, _ in hosts], "the United States' only vehicle opens with a law: no decision, no category")
        self.assertEqual([tag for tag, _ in hosts][0], "ENG")
        self.assertEqual([name for name, _, _ in categories], [bv.category(tag) for tag, _ in hosts])
        self.assertEqual(sorted(windows), sorted(bv.window(tag) for tag, _ in hosts))
        self.assertEqual([name for name, _, _ in guis], [bv.scripted_gui(tag) for tag, _ in hosts])
        for tag, listed in hosts:
            with self.subTest(host=tag):
                self.assertTrue(all(v.tag == tag for v in listed))
                self.assertEqual([v.slot for v in listed], [v.slot for v in vr.vehicles(PACK) if v.tag == tag])
                category, gui, window = get(categories, bv.category(tag)), get(guis, bv.scripted_gui(tag)), windows[bv.window(tag)]
                self.assertEqual(get(category, "scripted_gui"), bv.scripted_gui(tag))
                self.assertEqual(get(category, "allowed"), [("original_tag", "=", tag)])
                self.assertEqual(get(gui, "window_name").strip('"'), bv.window(tag))
                height = int(get(get(window, "size"), "height"))
                every = [value for key, _, value in window if key == "instantTextBoxType"]
                boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
                shown = {name for name, _, _ in get(gui, "triggers")}
                for look in ("mf", "wb1", "wb2"):
                    styled = [box for box in every if get(box, "name").endswith("_" + look)]
                    self.assertEqual(sorted(get(box, "text") for box in styled), sorted(get(box, "text") for box in boxes))
                    self.assertTrue(all(get(box, "name") + "_visible" in shown for box in styled + boxes))
                rows = [SimpleNamespace(slot=v.slot, stages=()) for v in listed]
                tc.check_table(self, window, gui, boxes, height, "CWIC_fv", rows, bv.LINES, meter=False, short="fv")
                # No other host's vehicle has a row here (seen in the game on 2026-12-23: the United Kingdom's
                # header listed the American investment companies and counted them, "0 of 3").
                texts = {get(box, "text").strip('"') for box in every}
                for v in vr.vehicles(PACK):
                    self.assertEqual(f"CWIC_fv_name_{v.slot}" in texts, v.tag == tag, v.name)
        # The count beside "In force" is the country's own vehicles, set where its list is made.
        yml = bv.YML.read_text(encoding="utf-8-sig")
        self.assertIn("of [?cwic_fv_ui_hosted|0]", re.search(r"^ CWIC_fv_header_line_1:0 (.*)$", yml, re.M).group(1))
        counts = {tag: sum(1 for v in vr.vehicles(PACK) if v.tag == tag) for tag in {v.tag for v in vr.vehicles(PACK)}}
        self.assertEqual((counts["USA"], counts["ENG"]), (1, 2))
        for tag, hosted in sorted(counts.items()):
            country = VehicleCountry(PACK, EFFECTS, fp.raw("100"), fp.raw("20"), tag=tag)
            country.run("cwic_fv_ensure")
            country.run("cwic_fv_sum_effects")
            self.assertEqual(country.saved["cwic_fv_ui_hosted"], hosted * ONE, tag)

    def test_a_vehicle_that_opens_with_a_law_says_where_the_law_is(self):
        # Seen in the game on 2026-12-23: the Funds page sent the American player to "the Sponsored Venture Funds
        # category", which the United States does not have (its companies follow the Sponsor's Ledger).
        sponsor_yml = (bv.MOD / "localisation" / "english" / "CWIC_Sponsor_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn(f' CWIC_sponsor_decisions:0 "{bv.SPONSOR_CATEGORY}"', sponsor_yml)
        yml = bv.YML.read_text(encoding="utf-8-sig")
        sloc = get_text(parse(bv.SLOC.read_text(encoding="utf-8")), "GetCWICFVSelLine3")
        laws = {m.key: m.name for m in sr.measures(sr.load())}
        sponsored = [v for v in vr.vehicles(PACK) if v.sponsor]
        self.assertEqual([v.key for v in sponsored], ["sbic"])
        for v in sponsored:
            key = f"CWIC_fv_sel_3_off_{v.slot}"
            words = re.search(rf"^ {key}:0 \"(.*)\"$", yml, re.M).group(1)
            self.assertIn(laws[v.sponsor], words)
            self.assertIn(bv.SPONSOR_CATEGORY, words)
            self.assertNotIn("Sponsored Venture Funds", words)
            # Its line comes before the general one, which is for a vehicle with a decision of its own.
            keys = [key for _, key in sloc]
            self.assertLess(keys.index(key), keys.index("CWIC_fv_sel_3_off"))
            self.assertEqual(len(next(trigger for trigger, k in sloc if k == key)), 2, "not set up, and this vehicle")
        for tag, _ in bv.hosts(PACK):
            self.assertIn(f' {bv.category(tag)}:0 "Sponsored Venture Funds"', yml)

    def test_the_decisions_page_names_the_category_the_country_has(self):
        # Seen in the game on 2026-12-23: the Decisions page's last line sent the American player to the same
        # category the United States does not have.
        yml = bv.YML.read_text(encoding="utf-8-sig")
        self.assertIn(' CWIC_fv_dec_more:0 "[GetCWICFVDecMore]"', yml)
        sloc = get_text(parse(bv.SLOC.read_text(encoding="utf-8")), "GetCWICFVDecMore")
        own = [trigger for trigger, key in sloc if key == "CWIC_fv_dec_more_own"]
        self.assertEqual([(t[0][0], t[0][2]) for t in own], [("original_tag", tag) for tag, _ in bv.hosts(PACK)])
        self.assertEqual([key for _, key in sloc][len(own):], ["CWIC_fv_dec_more_law", "CWIC_fv_dec_more_none"])
        self.assertEqual(sloc[-1][0], [], "a country with no vehicle is told nothing")
        self.assertEqual([(t[0], t[2]) for t in sloc[-2][0]], [("has_country_flag", bv.FLAG)])
        law = re.search(r'^ CWIC_fv_dec_more_law:0 "(.*)"$', yml, re.M).group(1)
        self.assertIn(bv.SPONSOR_CATEGORY, law)
        self.assertNotIn("Sponsored Venture Funds", law)
        self.assertIn("Sponsored Venture Funds", re.search(r'^ CWIC_fv_dec_more_own:0 "(.*)"$', yml, re.M).group(1))

    def test_a_count_of_one_is_written_in_the_singular(self):
        # Seen in the game on 2026-12-23: "in force since 1979, 1 companies."
        yml = bv.YML.read_text(encoding="utf-8-sig")
        parsed = parse(bv.SLOC.read_text(encoding="utf-8"))

        def words(key):
            return re.search(rf'^ {key}:0 "(.*)"$', yml, re.M).group(1)
        for v in vr.vehicles(PACK):
            rows = get_text(parsed, f"GetCWICFVRow{v.slot}")
            keys = [key for _, key in rows]
            for suffix in ("bought", "winding", "unpaid", "held"):
                one, many = f"CWIC_fv_row_{v.slot}_{suffix}_one", f"CWIC_fv_row_{v.slot}_{suffix}"
                self.assertEqual(keys.index(one) + 1, keys.index(many), "the singular is tried first")
                extra = [c for c in rows[keys.index(one)][0] if c not in rows[keys.index(many)][0]]
                self.assertEqual(len(extra), 1, "the same condition, and a count of one")
                self.assertIn(f"cwic_fv_ui_count_{v.slot}", str(extra[0]))
                self.assertIn("1 stake", words(one))
                self.assertNotIn("stakes", words(one))
                self.assertEqual(words(one).replace("1 stake", "N stakes"),
                                 words(many).replace(f"[?cwic_fv_ui_count_{v.slot}|0] stakes", "N stakes"))
        state = [key for _, key in get_text(parsed, "GetCWICFVSelState")]
        for n in (1, 2, 3):
            one, many = f"CWIC_fv_sel_state_{n}_one", f"CWIC_fv_sel_state_{n}"
            self.assertLess(state.index(one), state.index(many))
            self.assertEqual(words(one).replace("1 company", "N companies"),
                             words(many).replace("[?cwic_fv_sel_count|0] companies", "N companies"))
        # No other text puts a count straight before a plural noun.
        counted = re.findall(r'^ (\S+):0 "[^"]*\[\?\w+\|0\]§?!? (?:companies|stakes|vehicles|funds)\b', yml, re.M)
        for key in counted:
            self.assertIn(f" {key}_one:0 ", yml, f"{key} counts a plural and has no singular")

    def test_every_text_key_is_written(self):
        yml = bv.YML.read_text(encoding="utf-8-sig")
        keys = set(re.findall(r"^ (\S+):0 ", yml, re.M))
        used = set()
        for path in (bv.DECISIONS, bv.CATEGORIES, bv.GUI, bv.SLOC, bv.MODIFIERS):
            text = path.read_text(encoding="utf-8")
            used |= set(re.findall(r"\b(CWIC_fv_\w+)", text)) | set(re.findall(r"localization_key = (\S+)", text))
        for tag, _ in bv.hosts(PACK):
            for name, _, _ in get(parse(bv.DECISIONS.read_text(encoding="utf-8")), bv.category(tag)):
                used |= {name, name + "_desc"}
            used |= {bv.category(tag), bv.category(tag) + "_desc"}
            used -= {bv.window(tag), bv.scripted_gui(tag)}
        self.assertEqual(used - keys, set())
        self.assertNotIn("$", yml)

    def test_no_scripted_text_is_itself_a_key(self):
        # The game reads what a scripted text gives once more as a key, when it is one: the kind "guarantee" came
        # out as the game's own "Guaranteeing" on the Funds page (seen in the game, 2026-12-23).
        yml = bv.YML.read_text(encoding="utf-8-sig")
        values = dict(re.findall(r'^ (\S+):0 "(.*)"$', yml, re.M))
        reached = set(re.findall(r"localization_key = (\S+)", bv.SLOC.read_text(encoding="utf-8")))
        bare = sorted({values[key] for key in reached if re.fullmatch(r"\w+", values.get(key, ""))})
        self.assertIn("partner", bare, "the kinds are among the texts looked at")
        self.assertNotIn("guarantee", bare)
        self.assertEqual(set(bare) & set(values), set())
        wanted = re.compile(rb"^\s*(" + "|".join(bare).encode("ascii") + rb"):\d*\s", re.M)
        folders = [bv.YML.parent] + [f for f in GAME_TEXT if f.is_dir()]     # the mod's own text, and the game's where a copy is at hand
        for folder in folders:
            for path in sorted(folder.glob("*.yml")):
                found = wanted.search(path.read_bytes())
                self.assertIsNone(found, f"{found.group(1).decode() if found else ''} is a key in {path.name}")

    def test_the_decisions_open_and_close_on_the_record_dates(self):
        parsed = parse(bv.DECISIONS.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [bv.category(tag) for tag, _ in bv.hosts(PACK)])
        for tag, listed in bv.hosts(PACK):
            wanted = []
            for v in listed:
                wanted.append(f"CWIC_fv_enact_{v.key}")
                wanted += [f"CWIC_fv_top_up_{v.key}"] if v.flows or v.commitment else []
                wanted += [f"CWIC_fv_end_{v.key}"] if v.entry.get("end") else []
            block = get(parsed, bv.category(tag))
            self.assertEqual([name for name, _, _ in block], wanted, tag)
            for name, _, decision in block:
                self.assertEqual(get(decision, "allowed"), [("original_tag", "=", tag)], name)
            for v in listed:
                ends = bv.money_ends(v)
                last = [("date", "<", f"{ends}.1.1")] if ends else []
                enact = get(block, f"CWIC_fv_enact_{v.key}")
                # Not offered once its record's money has ended: set up later it would never be paid anything.
                self.assertEqual([row for row in get(enact, "visible") if row[:2] == ("date", "<")], last, v.key)
                if v.flows or v.commitment:         # a larger sum is offered only while a settlement can still pay it
                    visible = get(get(block, f"CWIC_fv_top_up_{v.key}"), "visible")
                    self.assertEqual([row for row in visible if row[0] == "date"], last, v.key)
                    # A commitment: only while a part of it is still to be called, counted from the year it was set up.
                    window = [("set_temp_variable", "=", [("cwic_fv_t", "=", "global.year")]),
                              ("subtract_from_temp_variable", "=", [("cwic_fv_t", "=", f"cwic_fv_since^{v.slot}")]),
                              ("check_variable", "=", [("cwic_fv_t", "<", str(v.calls + 1))])]
                    self.assertEqual([row for row in visible if row in window], window if v.commitment else [], v.key)
                # An AI country does not set up a vehicle the record has already wound down.
                ended = (v.entry.get("end") or {}).get("record")
                stops = [m for key, _, m in get(enact, "ai_will_do") if key == "modifier" and ("date", ">", bv.game_date(vr.day(ended), before=True) if ended else "") in m]
                self.assertEqual(len(stops), 1 if ended and v.record else 0, v.key)
                opens = v.day - dt.timedelta(days=1)
                self.assertIn(("date", ">", f"{opens.year}.{opens.month}.{opens.day}"), get(get(block, f"CWIC_fv_enact_{v.key}"), "visible"), v.key)
        decisions = get(parsed, bv.category("ENG"))
        names = [name for name, _, _ in decisions]
        self.assertEqual(names, ["CWIC_fv_enact_neb", "CWIC_fv_top_up_neb", "CWIC_fv_end_neb", "CWIC_fv_enact_ukhtf", "CWIC_fv_top_up_ukhtf"])
        neb = get(decisions, "CWIC_fv_enact_neb")
        self.assertEqual(get(neb, "allowed"), [("original_tag", "=", "ENG")])
        self.assertIn(("date", ">", "1975.11.11"), get(neb, "visible"))
        self.assertIn(("date", ">", "1979.7.18"), get(get(decisions, "CWIC_fv_end_neb"), "visible"))

    def test_the_licensed_companies_follow_the_lending_law(self):
        sbic = next(m for m in sr.measures(sr.load()) if m.key == "sbic")
        country = VehicleCountry(PACK, EFFECTS, fp.raw("100"), fp.raw("20"))
        country.flags.add("cwic_sp_has_ledger")
        country.arrays["cwic_sp_state"] = [0] * (sbic.slot + 1)
        country.arrays["cwic_sp_since"] = [0] * (sbic.slot + 1)
        country.run("cwic_fv_ensure")
        country.run("cwic_fv_follow")
        self.assertEqual(country.arrays["cwic_fv_state"][0], 0)
        country.arrays["cwic_sp_state"][sbic.slot], country.arrays["cwic_sp_since"][sbic.slot] = ONE, 1958 * ONE
        country.run("cwic_fv_follow")
        self.assertEqual((country.arrays["cwic_fv_state"][0], country.arrays["cwic_fv_since"][0]), (ONE, 1958 * ONE))
        country.arrays["cwic_sp_state"][sbic.slot] = 2 * ONE
        country.run("cwic_fv_follow")
        self.assertEqual(country.arrays["cwic_fv_state"][0], 2 * ONE)
        england = VehicleCountry(PACK, EFFECTS, fp.raw("100"), fp.raw("20"), tag="ENG")
        england.flags.add("cwic_sp_has_ledger")
        england.arrays.update(cwic_sp_state=[ONE] * (sbic.slot + 1), cwic_sp_since=[1958 * ONE] * (sbic.slot + 1))
        england.run("cwic_fv_ensure")
        england.run("cwic_fv_follow")
        self.assertEqual(england.arrays["cwic_fv_state"][0], 0, "only the USA's companies follow the American law")

    def test_seating_marks_only_the_hosts(self):
        for tag, seated in (("USA", True), ("ENG", True)):
            country = VehicleCountry(PACK, EFFECTS, fp.raw("100"), fp.raw("20"), tag=tag)
            country.run("cwic_fv_seat")
            self.assertEqual(bv.FLAG in country.flags, seated, tag)
        country = VehicleCountry(PACK, EFFECTS, fp.raw("100"), fp.raw("20"))
        country.tags["XXX"] = 99 * ONE                  # a country no vehicle names
        country.saved["THIS.id"] = 99 * ONE
        country.run("cwic_fv_seat")
        self.assertNotIn(bv.FLAG, country.flags)
        self.assertEqual(country.saved["global.cwic_fv_picks"], 2 * ONE)
        self.assertEqual(country.saved["global.cwic_fv_top_max"], 2 * ONE)
        self.assertEqual(country.saved["global.cwic_fv_call_floor"], fp.raw(vr.literal(PACK["design"]["call"]["floor_usd_m"])))


# --------------------------------------------------------------------------------------------- the steps
class Steps(unittest.TestCase):
    def test_the_national_enterprise_board_course(self):
        pair = Pair(self, money="300", tag="ENG")
        self.assertTrue(pair.enact("neb", 1975))
        self.assertFalse(pair.enact("neb", 1976), "enacted once")
        for year in (1975, 1976, 1977, 1978):
            pair.scale(k_of(year))
            pair.settle(year)
        self.assertEqual(pair.twin.paid[1] > 0, True)
        self.assertTrue(pair.wind_down("neb"))
        self.assertFalse(pair.wind_down("neb"))
        paid = pair.twin.paid[1]
        pair.settle(1979)
        self.assertEqual(pair.twin.paid[1], paid, "a vehicle winding down takes no more money")

    def test_a_wind_down_returns_the_states_share_of_the_unspent_money(self):
        pair = made(self, money="700")
        for key, year in (("part", 1956), ("guar", 1956), ("body", 1957)):
            pair.enact(key, year)
        pair.settle(1957)
        pair.settle(1958)
        for key in ("part", "guar", "body"):
            slot = pair.slot[key]
            cash, share, back, money = pair.twin.cash[slot], pair.twin.share[slot], pair.twin.back[slot], pair.twin.money
            self.assertGreater(cash, 0, key)
            self.assertTrue(pair.wind_down(key))
            left = fp.multiply(cash, share)
            self.assertEqual(pair.twin.cash[slot], 0, key)
            self.assertEqual(pair.twin.back[slot] - back, left, key)
            self.assertEqual(pair.twin.money > money, left > 0, key)
        self.assertEqual(pair.twin.share[pair.slot["guar"]], 0, "a guarantee's money is private: none of it is the state's")
        self.assertGreater(pair.twin.back[pair.slot["part"]], 0)
        self.assertLess(pair.twin.back[pair.slot["part"]], pair.twin.back[pair.slot["body"]] + pair.twin.paid[pair.slot["part"]])

    def test_one_commitment_is_called_in_yearly_parts_whenever_the_vehicle_is_set_up(self):
        years = MADE_UP["design"]["commitment"]["years"]
        self.assertNotEqual(years, PACK["design"]["commitment"]["years"], "the made-up pack does not share the real figure")
        part = fp.raw(vr.literal(21.54321 / years))
        for year in (1956, 1971, 2001):         # no calendar year is tied to it, and none is a measured vintage
            pair = made(self, money="700")
            slot = pair.slot["once"]
            self.assertTrue(pair.enact("once", year))
            pair.settle(year)
            self.assertEqual(pair.twin.paid[slot], 0, "the year it is set up pays nothing")
            pair.settle(year + 1)
            first = fp.multiply(part, pair.k)
            self.assertEqual(pair.twin.paid[slot], first, "an empty vehicle calls the whole part")
            self.assertEqual(pair.twin.raised[slot], fp.multiply(first, fp.raw("3")))
            paid = [first]
            for later in range(year + 2, year + years + 3):
                pair.settle(later)
                paid.append(pair.twin.paid[slot])
            self.assertTrue(all(a < b for a, b in zip(paid[:years - 1], paid[1:years])), "a part in each of its years")
            self.assertEqual(paid[years - 1:], [paid[years - 1]] * (len(paid) - years + 1), "and none after them")
            self.assertLess(paid[-1], fp.multiply(first, fp.raw("1.2")), "with nothing placed, the later parts only make good the fee")

    def test_a_part_the_treasury_cannot_pay_is_not_called_later(self):
        years = MADE_UP["design"]["commitment"]["years"]
        pair = made(self, money="0")
        slot = pair.slot["once"]
        pair.enact("once", 1960)
        pair.settle(1961)
        self.assertEqual((pair.twin.paid[slot], pair.twin.unpaid[slot]), (0, ONE))
        pair.money("700")
        self.assertTrue(pair.top_up("once"), "a larger commitment can be asked for while parts are still to be called")
        pair.settle(1962)
        part = fp.multiply(fp.multiply(fp.raw(vr.literal(21.54321 / years)), pair.twin.level[slot]), pair.k)
        self.assertEqual((pair.twin.paid[slot], pair.twin.unpaid[slot]), (part, 0))
        for year in range(1963, 1963 + years):
            pair.settle(year)
        self.assertGreater(pair.twin.paid[slot], part, "the last part makes good the fee")
        self.assertLess(pair.twin.paid[slot], fp.multiply(part, fp.raw("1.2")), "the part of 1961 is not made up for")

    def test_a_vehicle_calls_only_what_it_lacks(self):
        pair = made(self, money="700")
        for key, year in (("part", 1956), ("guar", 1956), ("body", 1957)):
            pair.enact(key, year)
        part, guar, body = (pair.slot[key] for key in ("part", "guar", "body"))
        pair.settle(1957)                       # nothing held: the whole sum
        state, private = fp.multiply(fp.raw("4.4"), pair.k), fp.multiply(fp.raw("9.9"), pair.k)
        self.assertEqual((pair.twin.paid[part], pair.twin.raised[guar]), (state, private))
        held, guar_held = pair.twin.cash[part], pair.twin.cash[guar]
        pair.settle(1958)                       # the fund still holds last year's money, less the fee
        ceiling = fp.add(fp.multiply(state, fp.raw("2.2")), state)
        due = fp.multiply(state, fp.divide(ceiling - held, ceiling))
        self.assertEqual(pair.twin.paid[part] - state, due, "the state's part of what the fund lacks")
        self.assertTrue(0 < due < state // 20, "which is the managers' fee, no more")
        self.assertEqual(pair.twin.raised[part], fp.add(fp.multiply(state, fp.raw("2.2")), fp.multiply(due, fp.raw("2.2"))), "with its private match")
        # The guaranteed fund's yearly sum is below the floor, so the floor is its ceiling: it may save up to it.
        floor = fp.multiply(fp.raw("12.3"), pair.k)
        self.assertGreater(floor, private)
        more = fp.multiply(private, fp.divide(floor - guar_held, private))
        self.assertEqual(pair.twin.raised[guar] - private, more, "a small vehicle's backers put in what it lacks to the floor")
        self.assertTrue(private // 5 < more < private // 3)
        whole = fp.multiply(fp.raw("13.3"), pair.k)
        self.assertEqual(pair.twin.paid[body], whole, "the body's first year")
        pair.settle(1959)
        self.assertTrue(0 < pair.twin.paid[body] - whole < whole // 50)
        # A year's sum below what the vehicle already holds calls nothing.
        pair.scale(fp.raw("2"))
        before = (pair.twin.paid[body], pair.twin.raised[guar], pair.twin.money)
        pair.settle(1960)
        self.assertEqual((pair.twin.paid[body], pair.twin.raised[guar], pair.twin.money), before)
        self.assertEqual(pair.twin.unpaid[body], 0, "nothing was due, so nothing is unpaid")

    def test_a_commitment_is_the_states_own_money_and_stands_alone(self):
        for change, word in ((lambda e: e.update(kind="guarantee", guarantee_share={"value": 0.5, "basis": "design"}), "only a partner or a state body"),
                             (lambda e: e.update(yearly_usd_m=[{"from_year": 1957, "value": 1, "basis": "design"}]), "or yearly sums"),
                             (lambda e: e["commitment"].update(value=0), "not above zero"),
                             (lambda e: e["commitment"].pop("basis"), "basis")):
            pack = copy.deepcopy(MADE_UP)
            change(pack["vehicles"][4])
            self.assertTrue(any(word in line for line in vr.problems(pack)), (word, vr.problems(pack)))

    def test_the_year_it_is_enacted_pays_nothing(self):
        pair = Pair(self, money="300", tag="ENG")
        pair.enact("neb", 1976)
        pair.settle(1976)
        self.assertEqual(pair.twin.paid[1], 0)
        pair.settle(1977)
        self.assertEqual(pair.twin.paid[1], fp.multiply(fp.raw("87.22"), pair.k))

    def test_an_empty_treasury_leaves_the_sum_unpaid(self):
        pair = Pair(self, money="0.5", tag="ENG")
        pair.enact("neb", 1975)
        pair.settle(1976)
        self.assertEqual(pair.twin.unpaid[1], ONE)
        pair.money("400")
        pair.settle(1977)
        self.assertEqual(pair.twin.unpaid[1], 0)

    def test_cash_held_for_trade_bills_leaves_the_sum_unpaid(self):
        pair = Pair(self, money="400", tag="ENG")
        pair.enact("neb", 1975)
        pair.trade_held("399.5")                        # the treasury holds 400; all but half a unit is set aside
        pair.settle(1976)
        self.assertEqual(pair.twin.unpaid[1], ONE)
        self.assertEqual(pair.twin.money, fp.raw("400"), "the held cash is not paid in")
        pair.trade_held("0")
        pair.settle(1977)
        self.assertEqual(pair.twin.unpaid[1], 0)
        self.assertLess(pair.twin.money, fp.raw("400"))

    def test_the_licensed_companies_take_what_the_law_lent(self):
        pair = Pair(self)
        pair.enact("sbic", 1958)
        pair.settle(1959, lent="3.25")
        due = fp.multiply(fp.raw("3.25"), pair.k)
        self.assertEqual(pair.twin.paid[0], due)
        self.assertEqual(pair.twin.raised[0], fp.multiply(due, fp.raw("1.81375")))
        self.assertEqual(pair.twin.money, fp.raw("5000"), "the law's own ledger pays the loans")
        pair.settle(1960, lent="0")

    def test_the_partner_fund_and_its_buy_out(self):
        pair = Pair(self, money="900", tag="ENG")
        pair.enact("ukhtf", 1999)
        pair.settle(2000)
        pair.settle(2001)
        pair.close("ukhtf", fp.raw("50"), fp.raw("20"))
        self.assertTrue(pair.buy_out("ukhtf", 2004))
        self.assertFalse(pair.buy_out("ukhtf", 2005))
        self.assertEqual(pair.twin.state[2], 3 * ONE)
        self.assertTrue(pair.mandate("ukhtf", 2005, stage=1), "bought out, its managers still pick")


class VintageMultiples(unittest.TestCase):
    """A partnership formed in 1981-2000 pays the company payout times that year's design factor, with no second fee
    or carry. A partnership formed earlier keeps both. The factor is aimed at the Cambridge median on the US book."""

    def test_a_1999_partnership_scales_the_exit_and_skips_the_fee(self):
        pair = Pair(self, money="900", tag="ENG")
        pair.enact("ukhtf", 1999)
        pair.settle(2000)
        slot = pair.slot["ukhtf"]
        self.assertGreater(pair.twin.cash[slot], 0, "the year's sum went in")
        self.assertEqual(pair.twin.fees[slot], 0, "a measured vintage does not take the annual fee")
        payout, cost = fp.raw("50"), fp.raw("20")
        before = pair.twin.back[slot]
        pair.close("ukhtf", payout, cost)
        paid = fp.multiply(payout, vr.vintage_factors()[1999])
        share = pair.twin.share[slot]
        got = pair.twin.back[slot] - before
        self.assertEqual(got, fp.multiply(paid, share), "the state's share of the scaled payout, with no carry")
        carry = fp.multiply(paid - cost, fp.raw("0.2"))
        self.assertGreater(carry, 0)
        self.assertNotEqual(got, fp.multiply(paid - carry, share), "the carry is not taken off a vintage payout")
        pair.close("ukhtf", 0, cost)
        self.assertEqual(pair.twin.back[slot] - before, got, "a write-off still pays nothing")

    def test_the_buy_out_year_does_not_bring_the_fee_back(self):
        # The buy-out reads the vehicle again. The fee rate is cleared after that read, or the option's last
        # year would charge a fee the multiple is already net of.
        pair = Pair(self, money="900", tag="ISR")
        pair.enact("yozma", 1993)
        slot = pair.slot["yozma"]
        for year in range(1994, 1999):
            pair.settle(year)
        self.assertEqual(pair.twin.state[slot], 3 * ONE, "bought at the settlement of the fifth year")
        self.assertEqual(pair.twin.fees[slot], 0)

    def test_a_1963_partnership_still_pays_the_fee_and_the_carry(self):
        pair = Pair(self, money="900", tag="JAP")
        pair.enact("jsbic", 1963)
        pair.settle(1964)
        slot = pair.slot["jsbic"]
        self.assertGreater(pair.twin.cash[slot], 0)
        self.assertGreater(pair.twin.fees[slot], 0, "a partnership formed before 1981 still pays the fee")
        payout, cost = fp.raw("50"), fp.raw("20")
        before = pair.twin.back[slot]
        pair.close("jsbic", payout, cost)
        carry = fp.multiply(payout - cost, fp.raw("0.2"))
        net = payout - carry
        self.assertEqual(pair.twin.back[slot] - before, fp.multiply(net, pair.twin.share[slot]))
        self.assertEqual(vr.Fund(PACK, 0).vintage_scale(slot), 0)

    def test_three_vintages_land_near_the_median(self):
        cfg = json.loads(vcr.DATA.read_text(encoding="utf-8"))
        score = PACK["design"]["score"]["private"]
        picks = PACK["design"]["picks_per_quarter"]["value"]
        factors = vr.vintage_factors()
        for year, target in ((1982, 1.74), (1995, 2.68), (1999, 0.80)):
            timeline = list(vcr.schedule(cfg, f"{year}-01-01"))
            factor = factors[year] / ONE
            mean = statistics.mean(runs.run(seed, cfg, timeline, 0, score, picks, "any", False, exit_factor=factor)["moic"]
                                   for seed in range(1, 81))
            self.assertLess(abs(mean - target), 0.15, f"{year}: mean {mean:.4f} against {target}")


class MadeUpSteps(unittest.TestCase):
    def test_every_kind_settles_as_the_twin(self):
        pair = made(self, money="2000")
        for key, year in (("lic", 1955), ("part", 1956), ("guar", 1956), ("body", 1957)):
            pair.enact(key, year)
        for year in range(1955, 1963):
            pair.scale(k_of(year))
            pair.settle(year, lent="1.5")
        self.assertGreater(pair.twin.raised[2], 0, "a guarantee draws private money")
        self.assertEqual(pair.twin.paid[2], 0, "and the state pays nothing in")

    def test_the_managers_take_up_their_option_in_its_last_year(self):
        # The Yozma term: an option on the state's share at cost and interest, for a set number of years.
        pair = made(self, money="2000")
        pair.enact("part", 1956)
        self.assertEqual(pair.twin.vehicles[1].option, 3)
        for year in (1957, 1958):
            pair.settle(year)
            self.assertEqual(pair.twin.state[1], ONE, f"{year}: the option still runs")
        pair.close("part", fp.raw("30"), fp.raw("10"))              # something came back before the buy-out
        paid, back, money = pair.twin.paid[1], pair.twin.back[1], pair.twin.money
        self.assertGreater(paid, back)
        pair.settle(1959)
        self.assertEqual(pair.twin.state[1], 3 * ONE, "bought out at the settlement of the third year")
        self.assertEqual(pair.twin.share[1], 0, "the state holds no share of it any more")
        price = fp.multiply(paid - back, fp.add(ONE, fp.multiply(fp.raw("0.06123"), 3 * ONE)))
        self.assertEqual(pair.twin.back[1] - back, price, "what the state had put in and not got back, with three years' interest")
        self.assertGreater(pair.twin.money, money, "the treasury is paid, and nothing more goes in that year")
        paid = pair.twin.paid[1]
        pair.settle(1960)
        self.assertEqual(pair.twin.paid[1], paid, "a fund its managers bought takes no more of the state's money")
        self.assertTrue(pair.mandate("part", 1960, stage=1), "its managers still pick")
        pair.close("part", fp.raw("50"), fp.raw("5"))
        self.assertEqual(pair.twin.back[1] - back, price, "and what it returns now is theirs")

    def test_a_vehicle_without_the_option_is_never_bought_out_by_the_settlement(self):
        pair = Pair(self, money="900", tag="ENG")
        pair.enact("ukhtf", 1999)
        for year in range(2000, 2012):
            pair.settle(year)
        self.assertEqual(pair.twin.state[2], ONE)

    def test_only_a_partner_has_the_option_and_for_whole_years(self):
        pack = copy.deepcopy(MADE_UP)
        self.assertEqual(vr.problems(pack), [])
        pack["vehicles"][2]["buyout"] = {"value": 3, "basis": "design"}
        self.assertTrue(any("only a partner" in line for line in vr.problems(pack)))
        pack = copy.deepcopy(MADE_UP)
        pack["vehicles"][1]["buyout"] = {"value": 2.5, "basis": "design"}
        self.assertTrue(any("whole number of years" in line for line in vr.problems(pack)))
        pack["vehicles"][1]["buyout"] = {"value": 5, "basis": "sourced", "source": "t"}
        self.assertTrue(any("no quotation" in line for line in vr.problems(pack)))

    def test_top_up_steps_to_the_most(self):
        pair = made(self)
        pair.enact("body", 1957)
        while pair.top_up("body"):
            pass
        self.assertEqual(pair.twin.level[3], fp.raw("1.9"))
        pair.settle(1958)

    def test_a_mandate_once_a_year_and_only_while_picking(self):
        pair = made(self)
        self.assertFalse(pair.mandate("part", 1957, 1, 2, 3, 1), "not enacted")
        pair.enact("part", 1956)
        self.assertTrue(pair.mandate("part", 1957, 1, 2, 3, 1))
        self.assertFalse(pair.mandate("part", 1957, 2, 0, 0, 0), "once a year")
        self.assertTrue(pair.mandate("part", 1958, 2, 0, 0, 0))
        pair.enact("body", 1957)
        pair.wind_down("body")
        self.assertFalse(pair.mandate("body", 1959), "a vehicle winding down picks nothing")

    def test_closing_stakes_of_every_kind(self):
        pair = made(self, money="3")
        for key, year in (("lic", 1955), ("part", 1956), ("guar", 1956), ("body", 1957)):
            pair.enact(key, year)
        for key in ("lic", "part", "guar", "body"):
            for payout, cost in (("0", "7.5"), ("12.34567", "4"), ("3", "3"), ("1", "9.99999")):
                pair.close(key, fp.raw(payout), fp.raw(cost))
        pair.money("0")
        pair.close("guar", 0, fp.raw("800"))
        self.assertEqual(pair.twin.unpaid[2], ONE, "a claim the treasury cannot meet stays unpaid")

    def test_picks_follow_the_mandate_and_the_purse(self):
        pair = made(self, money="900", k="3.71")
        pair.enact("part", 1956)
        pair.enact("body", 1957)
        pair.settle(1958)
        board = [deal(1, stage=1, sector=0, hub=0, signal="3", usd="2", mine=True),
                 deal(2, stage=3, sector=1, hub=1, signal="4", usd="1"),
                 deal(3, stage=2, sector=2, hub=0, signal="1", usd="0.5", mine=True),
                 deal(4, stage=4, sector=1, hub=2, signal="5", usd="900"),             # dearer than any purse
                 deal(5, stage=2, sector=4, hub=3, signal="4.5", usd="1", open_hub=False),
                 deal(6, stage=2, sector=1, hub=0, signal="2", usd="1", mine=True, tag=2),   # covert: never
                 deal(7, stage=1, sector=5, hub=0, signal="2.5", usd="1", mine=True, until=50),  # gone
                 deal(8, stage=3, sector=1, hub=0, signal="2.2", usd="3", mine=True)]
        entered = pair.pick(board)
        self.assertTrue(entered)
        self.assertNotIn(4, [uid for _, uid, _ in entered])
        pair.pick(board)              # nothing twice
        pair.mandate("part", 1958, stage=2, sec_a=2, abroad=1)
        pair.pick(board + [deal(9, stage=4, sector=1, hub=1, signal="3", usd="1"), deal(10, stage=3, sector=2, hub=2, signal="9", usd="1")])

    def test_a_random_course(self):
        """Many courses at random: every step, any order, odd sums and scales."""
        for seed in range(60):
            rng = random.Random(seed)
            pair = made(self, money=str(rng.choice((0.4, 30, 700, 5000))), k=f"{rng.uniform(2, 30):.5f}")
            uid = 100
            year = 1955
            for _ in range(40):
                action = rng.randrange(8)
                key = rng.choice(("lic", "part", "guar", "body", "once"))
                if action == 0:
                    pair.enact(key, year)
                elif action == 1:
                    year += 1
                    pair.scale(fp.raw(f"{rng.uniform(2, 30):.5f}"))
                    pair.settle(year - 1, lent=f"{rng.uniform(0, 9):.5f}")
                elif action == 2:
                    pair.wind_down(key)
                elif action == 3:
                    pair.top_up(key)
                elif action == 4:
                    pair.mandate(key, year, rng.randrange(3), rng.randrange(7), rng.randrange(7), rng.randrange(2))
                elif action == 5:
                    board = []
                    for _ in range(rng.randrange(1, 9)):
                        uid += 1
                        hub = rng.randrange(4)
                        board.append(deal(uid, stage=rng.randrange(1, 5), sector=rng.randrange(6), hub=hub,
                                          signal=f"{rng.uniform(0, 5):.3f}", usd=f"{rng.uniform(0.05, 6):.4f}",
                                          mine=hub < 2, tag=rng.choice((0, 0, 1, 2))))
                    pair.pick(board, week=pair.week + 13)
                elif action == 6 and pair.twin.count[pair.slot[key]] > 0:
                    pair.close(key, fp.raw(f"{rng.uniform(0, 40):.5f}"), fp.raw(f"{rng.uniform(0.1, 9):.5f}"))
                elif action == 7:
                    pair.buy_out("part", year)
                    pair.money(str(rng.choice((0, 3, 900))))


class PlantedFaults(unittest.TestCase):
    """The comparison catches a fault planted in the script."""

    def planted(self, old, new, tables=False):
        """The steps with a fault planted in them, or (tables) the made-up pack's tables with one."""
        text = STEPS.read_text(encoding="utf-8").replace("\r\n", "\n")
        table = bv.build_tables(MADE_UP)
        self.assertEqual((table if tables else text).count(old), 1, old)
        text, table = (text, table.replace(old, new)) if tables else (text.replace(old, new), table)
        return {**{k: v for k, v in HAND.items() if k.startswith("cwic_vc_")}, **as_blocks(text, "planted"), **as_blocks(table, "tables")}

    def assertCaught(self, old, new, tables=False):
        effects = self.planted(old, new, tables)
        with self.assertRaises(AssertionError):
            for seed in range(20):
                rng = random.Random(seed)
                pair = Pair(self, MADE_UP, effects, money="700", k="7.31")
                for key, year in (("lic", 1955), ("part", 1956), ("guar", 1956), ("body", 1957), ("once", 1956)):
                    pair.enact(key, year)
                pair.settle(1957, lent="2")
                pair.settle(1958, lent="1")
                pair.top_up("body")
                pair.mandate("part", 1958, 1, 0, 0, 1)
                hubs = [rng.randrange(3) for _ in range(8)]
                pair.pick([deal(i + 1, stage=rng.randrange(1, 5), sector=rng.randrange(6), hub=hubs[i], signal=f"{rng.uniform(0, 5):.2f}",
                                usd=f"{rng.uniform(0.1, 3):.3f}", mine=hubs[i] == 0) for i in range(8)])
                pair.close("part", fp.raw("9"), fp.raw("2"))
                pair.close("part", fp.raw("1"), fp.raw("4"))        # a loss: no carry on it
                pair.close("guar", fp.raw("1"), fp.raw("4"))
                pair.settle(1959, lent="1")                         # the partner's option runs out: its managers buy
                pair.buy_out("part", 1960)
                pair.wind_down("body")                              # its unspent money: all of it the state's
                pair.wind_down("guar")                              # and none of a guarantee's
                pair.settle(1960, lent="1")                         # the commitment's years are over
                pair.scale(fp.raw("1.3"))                           # a year's sum far below what the vehicles hold
                pair.settle(1961, lent="1")

    def test_the_fee_rate(self):
        self.assertCaught("multiply_temp_variable = { cwic_fv_fee = cwic_fv_fee_rate }", "multiply_temp_variable = { cwic_fv_fee = cwic_fv_carry_rate }")

    def test_the_private_match(self):
        self.assertCaught("add_to_variable = { cwic_fv_raised^cwic_fv_s = cwic_fv_extra }\n", "")

    def test_the_strict_best(self):
        self.assertCaught("check_variable = { cwic_fv_score > cwic_fv_best }", "check_variable = { cwic_fv_score > 0 }")

    def test_the_carry_on_gains(self):
        self.assertCaught("clamp_temp_variable = { var = cwic_fv_gain min = 0 }", "clamp_temp_variable = { var = cwic_fv_gain min = -100000 }")

    def test_the_option_waits_for_its_last_year(self):
        self.assertCaught("limit = { NOT = { check_variable = { cwic_fv_age < cwic_fv_option } } }",
                          "limit = { check_variable = { cwic_fv_age < cwic_fv_option } }")

    def test_the_option_counts_from_the_year_the_vehicle_was_set_up(self):
        self.assertCaught("subtract_from_temp_variable = { cwic_fv_age = cwic_fv_since^cwic_fv_s }\n", "")

    def test_the_option_is_taken_up(self):
        self.assertCaught("limit = { check_variable = { cwic_fv_option > 0 } }", "limit = { check_variable = { cwic_fv_option > 5 } }")

    def test_the_unspent_money_of_a_wind_down_is_shared(self):
        self.assertCaught("multiply_temp_variable = { cwic_fv_left = cwic_fv_share^cwic_fv_s }\n", "")

    def test_the_unspent_money_of_a_wind_down_leaves_the_vehicle(self):
        self.assertCaught("\t\tset_variable = { cwic_fv_cash^cwic_fv_s = 0 }\n\t\tif = {\n\t\t\tlimit = { check_variable = { cwic_fv_left > 0 } }",
                          "\t\tif = {\n\t\t\tlimit = { check_variable = { cwic_fv_left > 0 } }")

    def test_the_unspent_money_of_a_wind_down_is_counted_as_returned(self):
        self.assertCaught("add_to_variable = { cwic_fv_back^cwic_fv_s = cwic_fv_left }\n", "")

    def test_the_commitment_is_called_in_its_years_only(self):
        self.assertCaught("check_variable = { cwic_fv_age < 4 } } set_temp_variable = { cwic_fv_flow = 7.18107 }",
                          "check_variable = { cwic_fv_age < 40 } } set_temp_variable = { cwic_fv_flow = 7.18107 }", tables=True)

    def test_the_commitment_is_called_in_parts(self):
        self.assertCaught("set_temp_variable = { cwic_fv_flow = 7.18107 }", "set_temp_variable = { cwic_fv_flow = 21.54321 }", tables=True)

    def test_money_still_held_counts_against_the_years_sum(self):
        self.assertCaught("\t\t\t\t\tmultiply_temp_variable = { cwic_fv_flowed = cwic_fv_room }\n", "")

    def test_the_ceiling_counts_the_private_match(self):
        self.assertCaught("value = cwic_fv_flowed multiply = cwic_fv_match add = cwic_fv_flowed", "value = cwic_fv_flowed")

    def test_a_vehicle_that_holds_more_than_the_years_sum_calls_nothing(self):
        self.assertCaught("else = { set_temp_variable = { cwic_fv_flowed = 0 } }", "else = { set_temp_variable = { cwic_fv_room = 0 } }")

    def test_the_ceiling_has_a_floor(self):
        self.assertCaught("set_temp_variable = { cwic_fv_room = { value = global.cwic_fv_call_floor multiply = global.cwic_fv_k } }",
                          "set_temp_variable = { cwic_fv_room = 0 }")

    def test_the_floor_is_in_dollars_of_the_day(self):
        self.assertCaught("value = global.cwic_fv_call_floor multiply = global.cwic_fv_k", "value = global.cwic_fv_call_floor")

    def test_the_ceiling_is_the_years_sum_where_that_is_more(self):
        self.assertCaught("if = { limit = { check_variable = { cwic_fv_room < cwic_fv_all } } set_temp_variable = { cwic_fv_room = cwic_fv_all } }\n", "")

    def test_what_it_lacks_is_measured_against_its_own_cash(self):
        self.assertCaught("subtract_from_temp_variable = { cwic_fv_room = cwic_fv_cash^cwic_fv_s }", "subtract_from_temp_variable = { cwic_fv_room = cwic_fv_work^cwic_fv_s }")

    def test_the_buy_out_interest(self):
        self.assertCaught("value = global.cwic_fv_buyout_interest multiply = cwic_fv_years add = 1", "value = global.cwic_fv_buyout_interest multiply = cwic_fv_years add = 2")


# --------------------------------------------------------------------------------------------- the hooks
class HookFixture(campaign.Fixture):
    """test_campaign's fixture with the vehicles' few game commands."""

    def __init__(self):
        super().__init__()
        self.modifiers = set()

    def one(self, key, op, val, c):
        if key == "has_dynamic_modifier":
            return c.tag in self.modifiers
        if key == "original_tag":
            return c.tag == val
        return super().one(key, op, val, c)

    def execute(self, block, c):
        rest = []
        for row in block:
            if row[0] in ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier"):
                super().execute(rest, c)
                rest = []
                (self.modifiers.add if row[0] == "add_dynamic_modifier" else self.modifiers.discard if row[0] == "remove_dynamic_modifier" else (lambda _: None))(c.tag)
            else:
                rest.append(row)
        super().execute(rest, c)


class Hooks(unittest.TestCase):
    """The venture module's side: a vehicle's stake enters the position arrays, its exits go to the vehicle, and
    the quarter's investing is the vehicles' picks."""

    def setUp(self):
        self.fx = HookFixture()
        self.usa = self.fx.people[0]
        self.fx.st.gvars.update(year=1960, cwic_fv_picks=2, cwic_fv_top_step=0.5, cwic_fv_top_max=2, cwic_fv_buyout_interest=0.05,
                                cwic_fv_rescue_share=0.5, cwic_fv_call_floor=50)

    def outcome(self, c, out, q=2, age=4):
        """The registry tells position 0 its quarter: out 1 failure, 2 flotation, 3 a bid."""
        f = self.fx
        c.arrays["cwic_vc_pos_reg"][0] = 0
        for name, value in (("project", 0), ("ipo_factor", 1), ("out", out), ("roll", 500), ("age", age), ("stage", 3), ("quality", q), ("tag", 0), ("bubble", 0)):
            f.st.arrays["cwic_vc_reg_" + name] = [value]
        c.vars["cwic_vc_pi"] = 0
        f.run("apply_company", c)

    def held(self, slot=1, uid=201, stage=2, hub=0):
        f, c = self.fx, self.usa
        f.offer(uid=uid, stage=stage, hub=hub)
        self.vehicle(slot, 500)
        c.arrays["cwic_fv_abroad"][slot] = 1 if hub else 0       # a new mandate is home only
        f.execute(EFFECTS["cwic_fv_pick_quarter"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [uid])
        return c.arrays["cwic_vc_pos_cost"][0]

    def vehicle(self, slot, cash):
        f, c = self.fx, self.usa
        c.flags.add(bv.FLAG)
        f.execute(EFFECTS["cwic_fv_ensure"], c)
        c.arrays["cwic_fv_state"][slot] = 1
        c.arrays["cwic_fv_since"][slot] = 1958
        c.arrays["cwic_fv_share"][slot] = 1 if slot == 1 else 0
        c.arrays["cwic_fv_level"][slot] = 1
        c.arrays["cwic_fv_cash"][slot] = cash

    def test_a_pick_enters_a_stake_without_treasury_money(self):
        f, c = self.fx, self.usa
        f.offer(uid=201, stage=2)
        self.vehicle(1, 500)
        cash = c.vars["currentMoney"]
        f.execute(EFFECTS["cwic_fv_pick_quarter"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [201])
        self.assertEqual(c.arrays["cwic_vc_pos_fund"], [2])
        self.assertEqual(c.arrays["cwic_vc_pos_cost"], c.arrays["cwic_vc_pos_mark"])
        self.assertEqual(c.vars["currentMoney"], cash)
        self.assertEqual(c.arrays["cwic_fv_count"][1], 1)
        self.assertAlmostEqual(c.arrays["cwic_fv_cash"][1] + c.arrays["cwic_fv_work"][1], 500)
        f.execute(EFFECTS["cwic_fv_pick_quarter"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [201], "never the same company twice")

    def test_a_write_off_is_the_vehicles_loss(self):
        f, c = self.fx, self.usa
        f.ai.add("USA")                           # the AI is never asked
        cost = self.held()
        self.outcome(c, 1)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
        self.assertEqual(f.events, [])
        self.assertEqual(c.vars.get("cwic_vc_realised_total", 0), 0, "a vehicle's result is not the country's own")
        self.assertEqual(c.arrays["cwic_vc_pos_fund"], [])
        self.assertEqual(c.arrays["cwic_fv_count"][1], 0)
        self.assertAlmostEqual(c.arrays["cwic_fv_work"][1], 0)
        self.assertGreater(cost, 0)

    def test_an_exit_pays_the_state_share_not_the_whole(self):
        f, c = self.fx, self.usa
        f.offer(uid=201, stage=4, q=3)
        self.vehicle(1, 500)
        f.execute(EFFECTS["cwic_fv_pick_quarter"], c)
        cost = c.arrays["cwic_vc_pos_cost"][0]
        c.vars["cwic_vc_pi"] = 0
        c.arrays["cwic_vc_pos_pending"][0] = 2
        c.arrays["cwic_vc_pos_offer"][0] = cost * 3
        cash = c.vars["currentMoney"]
        c.vars["cwic_vc_choice"] = 0
        f.run("settle", c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
        self.assertEqual(c.vars.get("cwic_vc_realised_total", 0), 0)
        # a state body: all that comes back is the state's, and no carry
        self.assertAlmostEqual(c.arrays["cwic_fv_back"][1], cost * 3, places=3)
        self.assertAlmostEqual(c.vars["currentMoney"] - cash, cost * 3 / 1000, places=2)

    def test_the_countrys_own_stakes_still_pay_the_treasury(self):
        f, c = self.fx, self.usa
        f.offer(uid=201)
        self.assertEqual(f.buy(c), 1)
        self.assertEqual(c.arrays["cwic_vc_pos_fund"], [0])
        c.vars["cwic_vc_pi"] = 0
        c.arrays["cwic_vc_pos_pending"][0] = 2
        c.arrays["cwic_vc_pos_offer"][0] = 9000
        cash = c.vars["currentMoney"]
        c.vars["cwic_vc_choice"] = 0
        f.run("settle", c)
        self.assertGreater(c.vars["currentMoney"], cash)
        self.assertNotEqual(c.vars.get("cwic_vc_realised_total", 0), 0)

    def test_a_bid_for_a_home_company_asks_and_keeping_it_home_pays_less_and_teaches(self):
        f, c = self.fx, self.usa
        cost = self.held()
        self.outcome(c, 3, q=3)
        self.assertEqual(f.events, ["cwic_fv.1"])
        self.assertEqual(c.arrays["cwic_vc_pos_pending"], [3], "the stake waits for the answer")
        offer = c.arrays["cwic_vc_pos_offer"][0]
        self.assertAlmostEqual(c.vars["cwic_fv_ask_offer_usd"], offer / 4)
        cash = c.vars["currentMoney"]
        c.vars["cwic_fv_choice"] = 1
        f.execute(EFFECTS["cwic_fv_answer"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
        self.assertTrue(f.rewards, "keeping it home leaves a research bonus")
        self.assertAlmostEqual(c.arrays["cwic_fv_back"][1], offer * 0.8, places=3)
        self.assertAlmostEqual(c.vars["currentMoney"] - cash, offer * 0.8 / 1000, places=2)
        self.assertNotIn("cwic_fv_ask_open", c.flags)
        self.assertGreater(cost, 0)

    def test_an_unanswered_bid_is_consent_when_the_quarter_turns(self):
        f, c = self.fx, self.usa
        self.held()
        self.outcome(c, 3, q=3)
        offer = c.arrays["cwic_vc_pos_offer"][0]
        f.quarter(100)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
        self.assertAlmostEqual(c.arrays["cwic_fv_back"][1], offer, places=3)
        self.assertEqual(f.rewards, [])

    def test_a_bid_abroad_or_one_question_at_a_time_is_not_asked(self):
        f, c = self.fx, self.usa
        self.held(hub=1)
        self.outcome(c, 3, q=3)
        self.assertEqual(f.events, [])
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [], "settled at once, as before")

    def test_a_state_body_asks_when_to_float_and_may_wait(self):
        f, c = self.fx, self.usa
        self.held(stage=4)
        self.outcome(c, 2, q=3)
        self.assertEqual(f.events, ["cwic_fv.2"])
        c.vars["cwic_fv_choice"] = 2
        f.execute(EFFECTS["cwic_fv_answer"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_pending"], [12], "deferred a quarter")
        f.quarter(100)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])

    def test_a_private_vehicle_floats_without_asking(self):
        f, c = self.fx, self.usa
        self.held(slot=2, stage=4)
        self.outcome(c, 2, q=3)
        self.assertEqual(f.events, [])
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])

    def test_a_failing_home_company_may_be_taken_over(self):
        f, c = self.fx, self.usa
        cost = self.held()
        self.outcome(c, 1)
        self.assertEqual(f.events, ["cwic_fv.3"])
        self.assertEqual(c.arrays["cwic_vc_pos_pending"], [14])
        cash = c.vars["currentMoney"]
        c.vars["cwic_fv_choice"] = 3
        f.execute(EFFECTS["cwic_fv_answer"], c)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [201], "the company goes on")
        self.assertEqual(c.arrays["cwic_vc_pos_fund"], [0], "as the state's own holding")
        self.assertAlmostEqual(c.arrays["cwic_vc_pos_cost"][0], cost * 0.5)
        self.assertAlmostEqual(cash - c.vars["currentMoney"], cost * 0.5 / 1000, places=2)
        self.assertEqual(c.arrays["cwic_fv_count"][1], 0, "the board wrote its stake off")
        self.assertEqual(c.arrays["cwic_vc_pos_pending"], [0])

    def test_a_takeover_is_not_paid_from_cash_held_for_trade_bills(self):
        f, c = self.fx, self.usa
        self.held()
        self.outcome(c, 1)
        self.assertEqual(f.events, ["cwic_fv.3"])
        cash = c.vars["currentMoney"]
        ask = [("cwic_fv_can_pay_ask", "=", "yes")]
        self.assertTrue(f.all(ask, c))
        c.vars["trade_held"] = cash - c.vars["cwic_fv_ask_cash"] / 2    # half the price is free
        self.assertTrue(f.all(ask, c), "nothing kept yet: the answer's test is a day behind")
        f.execute(campaign.EFFECTS["cwic_fin_keep_held"], c)            # the day's refresh
        self.assertFalse(f.all(ask, c), "the first answer is not offered")
        self.assertFalse(f.all([("cwic_fv_can_answer_a", "=", "yes")], c))
        c.vars["cwic_fin_held"] = 0                                     # the order was placed after the refresh
        c.vars["cwic_fv_choice"] = 3
        f.execute(EFFECTS["cwic_fv_answer"], c)
        self.assertEqual(c.vars["currentMoney"], cash, "the held cash is not spent")
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [], "not affordable: the company fails")
        self.assertEqual(c.vars.get("cwic_fv_rescued", 0), 0)

    def test_a_failing_company_left_alone_fails_when_the_quarter_turns(self):
        f, c = self.fx, self.usa
        self.held()
        self.outcome(c, 1)
        f.quarter(100)
        self.assertEqual(c.arrays["cwic_vc_pos_uid"], [])
        self.assertEqual(c.arrays["cwic_fv_count"][1], 0)
        self.assertEqual(c.vars.get("cwic_vc_realised_total", 0), 0)

    def test_the_quarter_calls_the_vehicles_and_not_the_old_ai(self):
        pulse = blocks(FX / "CWIC_Venture_Capital_Engine.txt", only=("cwic_vc_pulse",))["cwic_vc_pulse"]
        text = repr(pulse)
        self.assertIn("cwic_fv_pick_quarter", text)
        self.assertNotIn("cwic_vc_ai_invest", text)

    def test_a_vehicles_stake_is_not_the_players_to_manage_or_debate(self):
        f, c = self.fx, self.usa
        f.offer(uid=201, stage=2)
        self.vehicle(1, 500)
        f.execute(EFFECTS["cwic_fv_pick_quarter"], c)
        c.vars["cwic_vc_idx"] = 0
        c.vars["cwic_vc_board_uid"] = 201
        self.assertFalse(f.all(campaign.CHECKS["cwic_vc_can_manage"], c))


# ------------------------------------------------------------------------------------------- the test mod for the game
MODULE = {**blocks(FX / "CWIC_Venture_Capital_IPO.txt", only=("cwic_vc_ipo_lookup",)),
          **blocks(FX / "CWIC_Venture_Capital_Engine.txt", only=("cwic_vc_enter_fund_stake", "cwic_vc_remove_position")),
          **blocks(FX / "CWIC_Venture_Capital_Syndicates.txt", only=("cwic_vc_extend_stake", "cwic_vc_archive")),
          **blocks(FX / "CWIC_Venture_Capital_Stories.txt", only=("cwic_vc_note_backing",)),
          **blocks(FX / "CWIC_Venture_Capital_Catalog.txt", only=("cwic_vc_check_hub_owner",))}
FIXTURE_SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "remove_from_array", "log")


class FixtureCountry(VehicleCountry):
    """The United States for the test mod: the module's own steps for entering, archiving and removing a position
    and for whose hub is whose run as they stand; the log keeps its lines as the game prints them."""

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in FIXTURE_SPECIAL:
                ordinary.append(row)
                continue
            ch.Country.execute(self, ordinary)
            ordinary = []
            key, _, arg = row
            if key == "log":
                self.logs.append(re.sub(r"\[\?([\w.^]+)\|(\d)\]", lambda m: fp.show(self.value(m[1]), int(m[2])), arg))
            elif key == "remove_from_array":
                del self.arrays[get(arg, "array")][self.value(get(arg, "index")) // ONE]
            elif key == "force_update_dynamic_modifier":
                assert self.modifier, "updated a modifier the country does not have"
                self.updates += 1
            else:
                assert get(arg, "modifier") == bv.MODIFIER
                assert self.modifier == (key == "remove_dynamic_modifier"), "the modifier was put on or taken off twice"
                self.modifier = key == "add_dynamic_modifier"
        ch.Country.execute(self, ordinary)

    def condition(self, key, op, arg):
        if key == "original_tag":
            return self.saved["THIS.id"] == self.tags.get(arg, -1)
        return super().condition(key, op, arg)


class GameFixture(unittest.TestCase):
    """The test mod for the game, run here first: its script through the interpreter, its log through its own check."""

    def run_fixture(self, spoil=None, day_after=True, year=1980, own_order=None):
        import contextlib
        import io
        import tempfile
        import vehicle_fixture as fixture
        files = fixture.render(PACK)
        country = FixtureCountry(PACK, {}, fp.raw("37.5"), fp.raw("6.12345"))
        # The economy's own sum of the cash held for trade bills runs as it stands in the economy's file.
        economy = (FX / "IC_Trade_Scripted_Effects.txt").read_text(encoding="utf-8-sig", errors="replace")
        held = parse(economy.split("\ncwic_trade_held = {", 1)[1].split("\n}", 1)[0])
        country.effects = {**EFFECTS, **MODULE, "cwic_trade_held": held,
                           **as_blocks(files["common/scripted_effects/zz_cwic_vehicle_fixture_effects.txt"], "the fixture's effects")}
        if spoil:
            country.effects[spoil] = []
        # The country's own open trade orders, as the economy keeps them: none, or one (quantity, price, freight rate).
        for name in fixture.TRQ_ARRAYS:
            country.arrays["cwic_trq_" + name] = []
        if own_order:
            for name in fixture.TRQ_ARRAYS:
                country.arrays["cwic_trq_" + name].append(fp.raw(own_order.get(name, "0")))
        orders = {name: list(country.arrays["cwic_trq_" + name]) for name in fixture.TRQ_ARRAYS}
        # A board and hubs of the module's own, which the test mod must put back.
        real = {"uid": [7 * ONE, 1001 * ONE], "until": [400 * ONE, 300 * ONE], "id": [7 * ONE, 113 * ONE]}
        for name in fixture.DEAL_ARRAYS:
            country.arrays["global.cwic_vc_deal_" + name] = list(real.get(name, [ONE, 2 * ONE]))
        country.arrays["global.cwic_vc_hub_open"] = [ONE, 0, ONE]
        country.saved.update({"global.year": year * ONE, "global.cwic_stock_day": 711000 * ONE, "global.cwic_sp_year": year * ONE,
                              "cwic_vc_carry": fp.raw("0.25"), "cwic_sp_y_year": (year - 1) * ONE, "cwic_sp_y_lent": fp.raw("3.5")})
        country.run("cwic_fv_seat")
        board = {name: list(country.arrays["global.cwic_vc_deal_" + name]) for name in fixture.DEAL_ARRAYS}
        country.temp.clear()
        country.run("cwic_vffx_run")
        self.assertEqual({name: country.arrays["global.cwic_vc_deal_" + name] for name in fixture.DEAL_ARRAYS}, board)
        self.assertEqual(country.arrays["global.cwic_vc_hub_open"], [ONE, 0, ONE])
        self.assertEqual({name: country.arrays["cwic_trq_" + name] for name in fixture.TRQ_ARRAYS}, orders,
                         "the planted trade order is out again, and the country's own orders are as they were")
        self.assertEqual(country.saved.get("cwic_fin_owed", 0), 0)
        # It leaves the treasury, the carry, the scales and the sponsor's lent year as it found them.
        for name, value in (("currentMoney", "37.5"), ("cwic_vc_carry", "0.25"), ("global.cwic_stock_k", "6.12345"),
                            ("global.cwic_fv_k", "6.12345"), ("cwic_sp_y_lent", "3.5")):
            self.assertEqual(country.saved[name], fp.raw(value), name)
        # The day after, as the hooks would call them: the vehicles' own pulse, then the fixture's last line.
        country.saved["global.cwic_stock_day"] += ONE
        country.temp.clear()
        if day_after:
            country.run("cwic_fv_pulse")
        country.temp.clear()
        country.run("cwic_vffx_after")
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.log"
            log.write_text("".join(f"[12:00:00][effect.cpp:1]: {line}\n" for line in country.logs), encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = fixture.check(log)
        return country, passed, printed.getvalue()

    def test_the_fixture_passes_its_own_check_here(self):
        import vehicle_fixture as fixture
        for year in (1949, 1980):
            country, passed, printed = self.run_fixture(year=year)
            self.assertTrue(passed, printed)
            self.assertNotIn("FAIL", printed)
            self.assertIn(fixture.MARKER, country.logs)
            self.assertTrue(country.logs[-1].startswith(f"{fixture.AFTER};{year};{year};"), country.logs[-1])
            # No planted position is left in the module; only the board of the day after is in force.
            self.assertEqual([u for u in country.arrays.get("cwic_vc_pos_uid", []) if u > fixture.UID0 * ONE], [])
            self.assertEqual(country.arrays["cwic_fv_state"], [0, ONE] + [0] * (len(PACK["vehicles"]) - 2), "only the board of the day after is in force")

    def test_the_test_mod_follows_the_rules_of_the_mod(self):
        import vehicle_fixture as fixture
        text = fixture.render(PACK)["common/scripted_effects/zz_cwic_vehicle_fixture_effects.txt"]
        # A loop names its variable on a line of its own; "{ value = x subtract = y }" is arithmetic.
        self.assertTrue(re.findall(r"(?m)^\s*value = [a-z]", text))
        self.assertFalse(re.findall(r"(?m)^\s*value = [a-z_]*[A-Z]", text), "loop variables in lower case")
        for match in re.finditer(r"NOT = \{ (.*?) \}", text):
            self.assertEqual(match[1].count("check_variable") + match[1].count("has_"), 1, match[0])
        self.assertFalse([n for n in re.findall(r"\d+\.(\d+)", text) if len(n) > 5], "literals of at most five decimals")

    def test_the_fixture_passes_with_cash_already_held_for_the_campaigns_own_trade_bills(self):
        # An order in transit with freight, as the economy would hold it: 3 x 2,500 / 1000, and freight
        # 3 x 2,500 x 0.02 / 1000: 7.65 units held before the fixture plants its own.
        order = {"id": "41", "qty": "3", "price": "2500", "frt": "0.02", "dlv": "-1"}
        country, passed, printed = self.run_fixture(own_order=order)
        self.assertTrue(passed, printed)
        self.assertIn("held for the campaign's own bills: 7.65000", printed)
        self.assertEqual(country.saved["cwic_fin_held"], fp.raw("7.65"), "the day after reads the country's own order alone")

    def test_the_check_fails_when_the_game_differs(self):
        for spoil in ("cwic_fv_fund_in", "cwic_vc_credit_payout", "cwic_fv_pay", "cwic_trade_held", "cwic_fin_collect", "cwic_fin_keep_held"):
            _, passed, printed = self.run_fixture(spoil=spoil)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL", printed)

    def test_the_check_fails_when_the_day_after_brings_no_settlement(self):
        _, passed, printed = self.run_fixture(day_after=False)
        self.assertFalse(passed)
        self.assertEqual([line[:7] for line in printed.splitlines() if line.startswith("FAIL")], ["FAIL  T", "FAIL  T"], printed)


if __name__ == "__main__":
    unittest.main()
