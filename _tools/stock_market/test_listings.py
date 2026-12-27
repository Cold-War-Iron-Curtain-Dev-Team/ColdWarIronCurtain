"""The company shares behind the issuers' slots (132 to 137) and the listings that end.

The shipped scripts run offline on the country fixture and are compared with engine_reference.py step by step.
"""
import re
import unittest
from copy import deepcopy
from datetime import date, timedelta
from functools import lru_cache

import build_catalog
import engine_reference as er
import fixedpoint as fp
import fixture
import fixture_endings
from content_harness import COMMON, Country, scripts
from guirender import parse
from history_path import game_day, week_of
from issuers import issuer_entries, issuers, record_slots, render_registry
from market_data import MarketData

ONE = fp.SCALE
LATE = range(132, 138)
REFERENCE = range(138, 144)  # gold and the currencies
SLOTS = 144
GM, EXXON, CHRYSLER, PAN_AM, UNITED_FRUIT, ANACONDA = LATE


@lru_cache(None)
def pack():
    return MarketData()


@lru_cache(None)
def knots():
    return scripts("scripted_effects", "Knots")


def run_days(country, engine, first, last):
    """Step the scripts and the twin through the same days."""
    for day in er.game_days(first, last):
        country.market(day=game_day(day), weekday=day.weekday())
        country.temp.clear()
        country.run("cwic_stock_run_day")
        engine.run_day(day)


def empty_market(seed=970):
    """A campaign whose exchanges have not opened yet, with the seeds of the reference."""
    country = Country(pack())
    country.effects.update(knots())
    for name in ("quote", "prior_close", "open_quote", "target_close"):
        country.arrays["global.cwic_stock_" + name] = [0] * len(country.array("quote"))
    country.arrays["global.cwic_stock_listed_slots"] = []
    country.saved["global.cwic_stock_fixed_seed"] = seed * ONE
    country.saved["global.cwic_ipo_cursor"] = len(country.arrays["global.cwic_ipo_date"]) * ONE  # no flotations here
    country.saved["currentMoney"] = 50 * ONE
    country.global_flags.add("cwic_stock_ai_paused")
    country.run("cwic_stock_init_portfolio")
    return country


class Slots(unittest.TestCase):
    def test_no_slot_of_an_older_save_moved(self):
        self.assertEqual(sorted(record_slots()), [*range(9), *LATE, *REFERENCE])
        self.assertEqual([x["slot"] for x in issuers()], list(range(9, 132)))
        entries = {entry["slot"]: entry["id"] for entry in issuer_entries(pack())}
        self.assertEqual((entries["9"], entries["131"]), (issuers()[0]["key"].lower(), "plessey"))
        names = {asset["slot"]: asset["ui_key"] for asset in pack().assets.values()}
        self.assertEqual([names[slot] for slot in LATE], ["GM", "Exxon", "Chrysler", "PanAm", "UnitedFruit", "Anaconda"])
        self.assertEqual([names[slot] for slot in REFERENCE], ["GOLD", "GBP", "DEM", "FRF", "CHF", "JPY"])

    def test_a_slot_with_two_owners_or_none_is_refused(self):
        for slot in (131, SLOTS + 1):
            broken = deepcopy(pack())
            broken.assets["anaconda"]["slot"] = slot
            with self.assertRaises(ValueError):
                render_registry(broken)
            with self.assertRaises(ValueError):
                dict(build_catalog.render_catalog(broken, COMMON.parent))

    def test_only_an_issuer_has_a_deal(self):
        c = Country(pack())
        deals = c.arrays["global.cwic_ipo_deal"]
        self.assertEqual({slot for slot, deal in enumerate(deals) if deal == 0}, set(record_slots()))
        self.assertTrue(all(len(c.arrays["global.cwic_ipo_" + key]) == SLOTS for key in ("base", "home", "sector", "state")))
        for public in (1, 9, 133, 138, 139, SLOTS):
            self.assertEqual(c.call("read_issuer", asset=public), 15)
        self.assertEqual(c.call("read_issuer", asset=10), 0)
        self.assertEqual(c.call("read_issuer", asset=132), 0)

    def test_no_script_tells_an_issuer_by_a_slot_number(self):
        """The two kinds share the slots, so only the deal tells them apart. The weekly record's fixed rows stay 0 to 8."""
        found = []
        for path in sorted((COMMON / "scripted_effects").glob("CWIC_Stock_Market_*.txt")):
            if path.stem.endswith(("Knots", "Tables", "Catalog", "Issuers")):
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                if re.search(r"cwic_stock_(api_)?asset [<>] [1-9]", line.split("#")[0]):
                    found.append((path.name, line.strip()))
        fixed_rows = "limit = { OR = { check_variable = { cwic_stock_asset < 9 } check_variable = { cwic_stock_record_close > 0 } } }"
        self.assertEqual(found, [("CWIC_Stock_Market_Screen.txt", fixed_rows)])

    def test_the_list_shows_the_exchanges_own_securities_first(self):
        c = Country(pack())
        c.arrays["global.cwic_stock_quote"] = [ONE] * SLOTS
        c.run("cwic_stock_list_tradable_slots")
        self.assertEqual([slot // ONE for slot in c.array("listed_slots")], [*range(9), *LATE, *REFERENCE, *range(9, 132)])

    def test_an_older_save_gains_the_new_slots_and_keeps_its_own(self):
        for before in (132, 138):
            with self.subTest(slots=before):
                self.grow(before)

    def grow(self, held):
        fresh = Country(pack())
        c = Country(pack())
        c.effects.update(knots())
        c.run("cwic_stock_init_portfolio")
        c.market(history_count=30)
        for name, values in list(c.arrays.items()):
            if len(values) == SLOTS:
                c.arrays[name] = [value + (slot if name.endswith("_quote") else 0) for slot, value in enumerate(values[:held])]
        c.arrays["global.cwic_ipo_state"][20] = 3 * ONE
        c.arrays["cwic_stock_lots"][2] = 7 * ONE
        before = deepcopy(c.arrays)
        c.run("cwic_stock_sync_catalog")
        c.run("cwic_stock_init_portfolio")
        for name, values in before.items():
            if len(values) == held:
                self.assertEqual(len(c.arrays[name]), SLOTS, name)
                self.assertEqual(c.arrays[name][:held], values, name)
        self.assertEqual(c.array("archive_first")[held:], [30 * ONE] * (SLOTS - held))
        for field in ("deal", "base", "home"):
            self.assertEqual(c.arrays["global.cwic_ipo_" + field], fresh.arrays["global.cwic_ipo_" + field])
        # The day after, on a Saturday: they open at the record's last close and are in the list at once.
        c.saved["global.cwic_stock_fixed_seed"] = 5 * ONE
        saturday = date(1960, 1, 2)
        c.market(day=game_day(saturday), weekday=5, week=week_of(saturday))
        c.run("cwic_stock_activate_core")
        for key, asset in pack().assets.items():
            if asset["slot"] >= held:
                self.assertEqual(c.array("quote")[asset["slot"]], er.round_price(pack().path(key).level(week_of(saturday))), key)
                self.assertIn(asset["slot"] * ONE, c.array("listed_slots"))


class Names(unittest.TestCase):
    def test_standard_oil_becomes_exxon_on_its_day(self):
        text = (COMMON / "scripted_localisation/CWIC_Stock_Market_Loc.txt").read_text(encoding="utf-8")
        block = text.split("name = GetCWICStockExxonName", 1)[1].split("defined_text", 1)[0]
        self.assertIn(f"global.cwic_stock_day > {game_day(date(1972, 10, 31))}", block)
        self.assertLess(block.index("called_1"), block.index("called_0"))
        english = (COMMON.parent / "localisation/english/CWIC_Stock_Market_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn(' CWIC_stock_exxon_called_0:0 "Standard Oil (N.J.) common stock"', english)
        self.assertIn(' CWIC_stock_exxon_called_1:0 "Exxon common stock"', english)
        self.assertIn(' CWIC_stock_exxon_name:0 "[GetCWICStockExxonName]"', english)
        self.assertNotIn('"Standard Oil (N.J.) common stock: Bought', english)


class Endings(unittest.TestCase):
    def test_the_catalogue_says_when_and_how_each_listing_ends(self):
        ends = {row["asset"]: (row["until"], row["ending"]["paid"]) for row in pack().catalog["listings"] if "until" in row}
        self.assertEqual(ends, {"united-fruit": ("1970-07-01", True), "anaconda": ("1977-01-13", True),
                                "pan-am": ("1991-09-25", False)})
        for key, (until, _) in ends.items():
            last = date.fromisoformat(until) - timedelta(days=1)
            self.assertEqual(pack().share_closes[key][-1].day, last)
            path = pack().path(key)
            self.assertEqual(er.round_price(path.level(week_of(last))), er.round_price(path.closes[week_of(last)]))

    def test_a_listing_that_ends_needs_a_weekday_a_source_and_a_text(self):
        def broken(**changes):
            market = deepcopy(pack())
            row = next(row for row in market.catalog["listings"] if row["asset"] == "united-fruit")
            for key, value in changes.items():
                if value is None:
                    del row[key]
                elif key in ("until", "ending"):
                    row[key] = value
                else:
                    row["ending"][key] = value
            return market
        broken().validate_catalog()
        for changes in ({"ending": None}, {"until": None}, {"until": "1970-07-05"}, {"paid": 1}, {"source": "nobody"},
                        {"text": ""}, {"text": "worth $36"}):
            with self.assertRaises(ValueError, msg=str(changes)):
                broken(**changes).validate_catalog()

    def test_a_campaign_quotes_no_share_outside_its_listing(self):
        for start, missing in ((date(1970, 6, 29), set()), (date(1970, 7, 1), {UNITED_FRUIT}),
                               (date(1980, 1, 1), {UNITED_FRUIT, ANACONDA}), (date(1991, 9, 25), {UNITED_FRUIT, ANACONDA, PAN_AM})):
            c, engine = empty_market(), er.Engine(pack(), fixed_seed=970)
            run_days(c, engine, start, start)
            self.assertEqual({slot for slot in LATE if not c.array("quote")[slot]}, missing, start)
            self.assertEqual({asset.slot for asset in engine.assets if not asset.quote}, missing, start)

    def test_weekly_and_daily_twins_end_a_listing_alike(self):
        first, last = date(1991, 9, 2), date(1991, 10, 20)
        daily, weekly = er.Engine(pack(), fixed_seed=3), er.Engine(pack(), fixed_seed=3)
        daily.run(first, last)
        weekly.run_weeks(first, last)
        self.assertEqual(daily.endings, weekly.endings)
        self.assertEqual([(week, slot, paid) for week, slot, _, paid in daily.endings], [(week_of(date(1991, 9, 24)), PAN_AM, False)])
        self.assertEqual(*([(row.week, row.slot, row.close) for row in engine.records] for engine in (daily, weekly)))

    def play(self, change=None):
        """Part L of the game fixture on the shipped scripts: the country after it, and the failed checks."""
        c = Country(pack())
        c.effects.update(knots())
        c.global_flags.add("cwic_stock_ai_paused")
        c.run("cwic_stock_init_portfolio")
        source = next(text for name, text in fixture.render(pack()).items() if "scripted_effects" in name)
        c.effects.update({key: value for key, _, value in parse(source) if key != "cwic_fx_run"})
        c.effects["cwic_stock_open_screen"] = parse("set_country_flag = cwic_stock_screen_open")
        if change:
            change(c)
        part = source.split('log = "CWIC_FX;begin;L"')[1].split('log = "CWIC_FX;end;L"')[0]
        c.execute(parse(part))
        lines = [line.split(";") for line in c.logs if line.startswith(("CWIC_FX;ending", "CWIC_MKT_END"))]
        report = fixture.Report()
        fixture_endings.check(pack(), lines, report)
        return c, [name for name, passed, _ in report.rows if not passed]

    def test_holders_are_settled_once_and_the_share_stays_closed(self):
        c, failed = self.play()
        self.assertEqual(failed, [])
        self.assertEqual(c.events.count(4), 2)  # one report for each share held, none after
        for name in ("quote", "open_quote", "prior_close", "target_close", "lots_out"):
            self.assertEqual(c.array(name)[PAN_AM], 0, name)

    def test_planted_faults_are_seen(self):
        def cut(name, text, with_=""):
            def change(c):
                path = COMMON / "scripted_effects/CWIC_Stock_Market_Endings.txt"
                body = path.read_text(encoding="utf-8")
                self.assertIn(text, body)
                blocks = {key: value for key, _, value in parse(body.replace(text, with_, 1))}
                c.effects[name] = blocks[name]
            return change
        faults = {
            "holders not paid": cut("cwic_stock_end_listings", "cwic_stock_pay_out = yes"),
            "cancelled shares paid": cut("cwic_stock_pay_out", " multiply = global.cwic_stock_ending_pays^cwic_stock_end_row"),
            "a commission kept": cut("cwic_stock_pay_out", "cwic_stock_fee = 0", "cwic_stock_fee = 0.1"),
            "the lots stay": cut("cwic_stock_pay_out", "cwic_stock_record_priced_order = yes"),
            "the quote stays": cut("cwic_stock_end_listings", "set_variable = { global.cwic_stock_quote^cwic_stock_asset = 0 }"),
            "the screen stays": cut("cwic_stock_end_listings", "set_variable = { cwic_stock_screen_slot = global.cwic_stock_listed_slots^0 }"),
        }
        for name, change in faults.items():
            with self.subTest(fault=name):
                self.assertNotEqual(self.play(change)[1], [])

    def test_the_weeks_of_a_closed_share_stay_in_the_record(self):
        c, engine = empty_market(), er.Engine(pack(), fixed_seed=970)
        run_days(c, engine, date(1970, 6, 15), date(1970, 6, 17))
        c.temp.clear()
        c.saved["cwic_st_fund_cash"] = 50000 * ONE
        c.temp.update({"cwic_stock_asset": UNITED_FRUIT * ONE, "cwic_stock_order": 2 * ONE})
        c.run("cwic_stock_execute_order")
        run_days(c, engine, date(1970, 6, 18), date(1970, 7, 19))
        closes = {(r.week, r.slot): r.close for r in engine.records}
        first = week_of(date(1970, 6, 15))
        shown = {}
        for index in range(c.saved["global.cwic_stock_history_count"] // ONE):
            c.saved["cwic_stock_screen_week"] = index * ONE
            c.run("cwic_stock_screen_read_week")
            rows = dict(zip([slot // ONE for slot in c.arrays["cwic_stock_screen_history_ids"]], c.arrays["cwic_stock_screen_closes"]))
            shown[first + index] = rows.get(UNITED_FRUIT)
            self.assertEqual({slot for slot in LATE if slot in rows}, set(LATE) - ({UNITED_FRUIT} if index > 2 else set()))
        self.assertEqual(shown, {first + i: closes.get((first + i, UNITED_FRUIT)) for i in range(5)})
        self.assertEqual([shown[first + i] is None for i in range(5)], [False, False, False, True, True])
        self.assertEqual([row for row in c.events if row == 4], [4])


if __name__ == "__main__":
    unittest.main()
