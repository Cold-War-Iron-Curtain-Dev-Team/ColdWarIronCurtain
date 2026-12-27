"""Gold and the currencies: prices without an exchange. Their paths, what moves them and what does not."""
import unittest
from copy import deepcopy
from datetime import date, timedelta
from functools import lru_cache

import build_links
import engine_reference as er
import fixedpoint as fp
import links
from content_harness import Country, scripts
from history_path import game_day, last_close_before, monday, week_of
from market_data import MarketData, iso_date

ONE = fp.SCALE
SLOTS = {"gold": 138, "pound": 139, "mark": 140, "french-franc": 141, "swiss-franc": 142, "yen": 143}


@lru_cache(None)
def pack():
    return MarketData()


@lru_cache(None)
def knots():
    return scripts("scripted_effects", "Knots")


def closes(records, slot):
    return {record.week: record.close for record in records if record.slot == slot}


class Paths(unittest.TestCase):
    def test_the_pack_quotes_gold_and_five_currencies(self):
        self.assertEqual({key: pack().assets[key]["slot"] for key in pack().references()}, SLOTS)
        self.assertEqual([pack().host(key) for key in SLOTS], [None] * 6)
        self.assertNotIn(None, pack().hosts())

    def test_an_official_price_prints_the_same_figure_every_week_of_its_time(self):
        for key in SLOTS:
            reference, path = pack().assets[key]["reference"], pack().path(key)
            steps = [(iso_date(item["from"]), item) for item in reference["official"]]
            ends = [day for day, _ in steps[1:]] + [iso_date(reference["market_from"])]
            for (day, item), end in zip(steps, ends):
                with self.subTest(asset=key, since=item["from"]):
                    first, last = max(week_of(date(1949, 5, 23)), last_close_before(day) + 1), last_close_before(end)
                    self.assertLessEqual(first, last)
                    self.assertEqual(len({path.level(week) for week in range(first, last + 1)}), 1)
                    want = item.get("price") or 100 * reference["units"] / item["units_per_usd"]
                    self.assertAlmostEqual(path.level(first) / ONE, want, places=4)

    def test_the_known_steps_fall_in_their_week(self):
        """The pound at 4.03, 2.80 and 2.40 dollars; gold at 35 dollars until 1960; the mark at 25 cents from March 1961."""
        def price(key, day):
            return er.round_price(pack().path(key).level(week_of(day))) / ONE

        self.assertEqual([price("pound", d) for d in (date(1949, 9, 16), date(1949, 9, 19), date(1967, 11, 17), date(1967, 11, 20))],
                         [403, 280, 280, 240])
        self.assertEqual({price("gold", monday(week)) for week in range(week_of(date(1949, 5, 23)), week_of(date(1959, 12, 21)))}, {35})
        self.assertEqual([price("mark", d) for d in (date(1961, 3, 3), date(1961, 3, 6))], [23.81, 25])

    def test_every_campaign_prints_the_official_price_and_then_goes_its_own_way(self):
        engines = [er.Engine(pack(), fixed_seed=seed).run_weeks(date(1965, 1, 4), date(1974, 12, 31)) for seed in (3, 71)]
        for key, slot in SLOTS.items():
            path, (a, b) = pack().path(key), (closes(records, slot) for records in engines)
            with self.subTest(asset=key):
                self.assertTrue(all(a[week] == b[week] == er.round_price(path.level(week)) for week in a if week <= path.still))
                later = [week for week in a if week > path.still]
                self.assertGreater(sum(a[week] != b[week] for week in later), len(later) / 2)
                # and meets the record again at every published average
                for week in set(path.anchors) & set(later):
                    self.assertEqual(a[week], er.round_price(path.level(week)))

    def test_a_faulty_definition_is_refused(self):
        def broken(change):
            market = deepcopy(pack())
            change(market.assets["mark"], market)
            with self.assertRaises(ValueError):
                market.validate_catalog()

        broken(lambda mark, _: mark["reference"].update(market_from="1949-09-19"))
        broken(lambda mark, _: mark["reference"]["official"].reverse())
        broken(lambda mark, _: mark["reference"]["official"][0].update(source="nowhere"))
        broken(lambda mark, _: mark["reference"]["official"][0].update(units_per_usd=0))
        broken(lambda mark, _: mark["reference"].update(moves_from="1950-01-01"))
        broken(lambda mark, _: mark["reference"].update(series="sec-composite-5759"))
        broken(lambda mark, _: mark.pop("issuer"))
        broken(lambda mark, _: mark.update(currency="gbp"))
        broken(lambda _, market: next(x for x in market.catalog["listings"] if x["asset"] == "mark").update(venue="london"))
        broken(lambda _, market: next(x for x in market.catalog["listings"] if x["asset"] == "ibm-common").update(venue="reference"))
        broken(lambda _, market: market.catalog["venues"]["reference"]["fees"].append({"from": "1945-05-23"}))


class NoHost(unittest.TestCase):
    """What strikes a country's exchange, or every exchange, is no news of gold or of a currency."""

    START = date(1989, 1, 2)

    def run_with(self, change=None, shocks=None):
        engine = er.Engine(pack(), fixed_seed=17, shocks=shocks)
        for host in engine.host_order:
            engine.economy[host] = {"year_index": 1, "growth": 0, "conditions": {}}
            engine.links[host].looks = engine.links[host].config["episodes"]["settle_weeks"]
        engine.run(self.START, self.START + timedelta(days=6))
        if change:
            change(engine)
        engine.run(self.START + timedelta(weeks=1), self.START + timedelta(weeks=3, days=6))
        return engine

    def references(self, engine):
        return [(row.week, row.slot, row.close) for row in engine.records if row.slot in SLOTS.values()]

    def test_wars_crises_growth_and_market_rules_leave_them_alone(self):
        calm = self.run_with()
        week = week_of(self.START) + 1

        def crises(engine):
            engine.world["first_nuclear_use"] = True
            for host in engine.host_order:
                engine.economy[host]["conditions"].update(nuclear_strike=True, financial_crisis="EXTREME")
                engine.links[host].growth["factor"] = fp.raw("0.1")
                engine.swing[host] = fp.raw("2")

        struck = self.run_with(crises, {(week, None): ["world_war"]})
        self.assertEqual(self.references(struck), self.references(calm))
        self.assertNotEqual(closes(struck.records, 0), closes(calm.records, 0))

    def test_a_shock_of_one_price_moves_that_price_only(self):
        calm = self.run_with()
        struck = self.run_with(lambda engine: engine.queue_shock(0, fp.raw("0.5"), slot=SLOTS["gold"]))
        for key, slot in SLOTS.items():
            a, b = closes(calm.records, slot), closes(struck.records, slot)
            last = max(a)
            self.assertAlmostEqual(b[last] / a[last], 1.5 if key == "gold" else 1, places=3, msg=key)

    def test_a_broken_peg_moves_that_country_s_money_once(self):
        look = links.CurrencyLook()
        settle = look.settle
        self.assertEqual([look.week(week in (2, settle + 1, settle + 2, settle + 4)) for week in range(settle + 6)],
                         [week in (settle + 1, settle + 4) for week in range(settle + 6)])
        self.assertEqual(look.change, fp.raw("-0.15"))
        late = links.CurrencyLook()   # broken while the market took stock, and still so after it: no news
        self.assertFalse(any(late.week(True) for _ in range(settle + 5)))

        def breaks(engine):
            for _, _, look in engine.currencies:
                look.looks = settle
            engine.economy["WGR"] = {"conditions": {"peg_break": True}}

        calm, broken = self.run_with(), self.run_with(breaks)
        self.assertEqual([entry[2:] for entry in broken.link_log if entry[0] == "currency"], [(SLOTS["mark"] + 1, fp.raw("-0.15"), 1)])
        last = max(closes(calm.records, 0))
        for key, slot in SLOTS.items():
            ratio = closes(broken.records, slot)[last] / closes(calm.records, slot)[last]
            self.assertAlmostEqual(ratio, 0.85 if key == "mark" else 1, places=3, msg=key)


class Scripts(unittest.TestCase):
    """The game's scripts against the twin, through the offline interpreter."""

    def market(self, day, seed):
        country = Country(pack())
        country.effects.update(knots())
        for name in ("quote", "prior_close", "open_quote", "target_close"):
            country.arrays["global.cwic_stock_" + name] = [0] * len(country.array("quote"))
        country.arrays["global.cwic_stock_listed_slots"] = []
        country.saved["global.cwic_stock_fixed_seed"] = seed * ONE
        country.saved["global.cwic_ipo_cursor"] = len(country.arrays["global.cwic_ipo_date"]) * ONE  # no flotations here
        country.global_flags.add("cwic_stock_ai_paused")
        country.run("cwic_stock_init_portfolio")
        return country, er.Engine(pack(), fixed_seed=seed)

    def test_every_session_equals_the_twin_through_the_changes(self):
        """September 1949, the fall of the pound of 1967, and the first weeks a currency floats."""
        for first, last in ((date(1949, 9, 12), date(1949, 10, 2)), (date(1967, 11, 13), date(1967, 11, 26)),
                            (iso_date(pack().assets["yen"]["reference"]["market_from"]) - timedelta(days=12),) * 2):
            last = first + timedelta(days=27) if last == first else last
            country, engine = self.market(first, 40)
            for day in er.game_days(first, last):
                country.market(day=game_day(day), weekday=day.weekday())
                country.temp.clear()
                country.run("cwic_stock_run_day")
                engine.run_day(day)
                for key, slot in SLOTS.items():
                    self.assertEqual(country.array("quote")[slot], engine.by_slot[slot].quote, (day, key))
            self.assertTrue(all(engine.by_slot[slot].quote for slot in SLOTS.values()))

    def test_no_exchange_no_charge_and_never_shut(self):
        country = Country(pack())
        self.assertEqual(country.array("host")[138:], [0] * 6)
        self.assertEqual(country.arrays["global.cwic_ipo_base"][138:], [-ONE] * 6)
        self.assertEqual(country.call("read_asset", asset=139), 0)
        self.assertEqual([country.out(name) for name in ("host", "open", "price", "buy_fee_pct", "sell_fee_pct", "float_limit", "volatility_pct")],
                         [0, ONE, 35 * ONE, 0, 0, -ONE, 0])
        self.assertTrue(country.check("venue_open", asset=139))
        country.closed = set(country.tags.values())   # every country fallen
        self.assertTrue(country.check("venue_open", asset=144))
        self.assertFalse(country.check("venue_open", asset=1))

    def test_the_scripted_look_at_a_currency_equals_the_twin(self):
        country = Country(pack())
        country.effects.update(scripts("scripted_effects", "Links Link_Tables"))
        country.run("cwic_stock_links_constants")
        twin, flag = links.CurrencyLook(), "CWIC_fx_pegged_currency_break"
        for week in range(twin.settle + 8):
            held = week in (1, twin.settle - 1, twin.settle + 1, twin.settle + 2, twin.settle + 5)
            (country.flags.add if held else country.flags.discard)(flag)
            country.array("next_mult")[SLOTS["pound"]] = ONE
            country.temp["cwic_sl_currency"] = (SLOTS["pound"] + 1) * ONE
            country.logs.clear()
            country.run("cwic_stock_links_currency")
            falls = twin.week(held)
            self.assertEqual(country.array("next_mult")[SLOTS["pound"]], ONE + twin.change if falls else ONE, week)
            self.assertEqual(country.logs, [f"CWIC_LINK;currency;220;{SLOTS['pound'] + 1};-0.15000;1"] if falls else [], week)

    def test_each_currency_is_looked_at_in_the_country_that_issues_it(self):
        body = build_links.render_tables(pack()).split("cwic_stock_links_every_currency = {")[1].split("\n}")[0]
        self.assertEqual([line.split(" = ")[0].strip() for line in body.strip().splitlines()], ["ENG", "WGR", "FRA", "SWI", "JAP"])
        for line, number in zip(body.strip().splitlines(), range(140, 145)):
            self.assertIn(f"cwic_sl_currency = {number} }}", line)

    def test_the_list_has_a_filter_for_them(self):
        country = Country(pack())
        country.saved["cwic_stock_filter"] = 7 * ONE
        country.run("cwic_stock_click_filter")
        self.assertEqual([slot // ONE for slot in country.arrays["cwic_stock_filtered"]], [138, 139, 140, 141, 142, 143])
        self.assertEqual(country.saved["cwic_stock_screen_slot"], 138 * ONE)
        country.run("cwic_stock_click_filter")
        self.assertEqual(country.saved["cwic_stock_filter"], 0)
        country.saved["cwic_stock_filter"] = 4 * ONE   # London's own list has no currency in it
        country.run("cwic_stock_filter_rows")
        self.assertEqual([slot // ONE for slot in country.arrays["cwic_stock_filtered"]], [3])


if __name__ == "__main__":
    unittest.main()
