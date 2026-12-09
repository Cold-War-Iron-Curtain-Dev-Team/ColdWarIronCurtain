"""The price path, the engine's reference and the files compiled from them."""

import random
import re
import unittest
from datetime import date

import build_baselines
import engine_reference as er
import fidelity_report
import fixedpoint as fp
from history_path import PATH_START, friday, week_of
from market_data import MarketData

ONE = fp.SCALE
START = date(1949, 5, 23)
MARKET = MarketData()


def prime(number):
    if number < 2 or number % 2 == 0:
        return number == 2
    factor = 3
    while factor * factor <= number:
        if number % factor == 0:
            return False
        factor += 2
    return True


def prime_factors(number):
    factors, factor = set(), 2
    while factor * factor <= number:
        while number % factor == 0:
            factors.add(factor)
            number //= factor
        factor += 1
    if number > 1:
        factors.add(number)
    return factors


class Generators(unittest.TestCase):
    def test_full_period_and_schrage(self):
        definitions = MARKET.catalog["engine"]["generators"]
        self.assertEqual(len({item["modulus"] for item in definitions.values()}), len(definitions))
        for name, definition in definitions.items():
            with self.subTest(generator=name):
                modulus, multiplier, quotient, remainder = er.generator(definition)
                self.assertTrue(prime(modulus))
                # A primitive root: the sequence visits every state from 1 to modulus - 1 before it repeats.
                for factor in prime_factors(modulus - 1):
                    self.assertNotEqual(pow(multiplier, (modulus - 1) // factor, modulus), 1)
                self.assertLess(remainder, quotient)
                # No intermediate of a step leaves the range the game computes exactly.
                self.assertLess(multiplier * quotient, 2 ** 31)
                state = 1
                for value in [1, 2, quotient - 1, quotient, quotient + 1, modulus - 1, 123456, 1999000]:
                    self.assertEqual(er.advance(value * ONE, modulus, multiplier, quotient, remainder),
                                     value * multiplier % modulus * ONE)
                for _ in range(2000):
                    state = er.advance(state * ONE, modulus, multiplier, quotient, remainder) // ONE
                    self.assertTrue(0 < state < modulus)

    def test_normal_and_bridge_tables(self):
        engine = MARKET.catalog["engine"]
        normal = er.normal_table(engine["normal_table_size"])
        self.assertEqual(len(normal), 1024)
        self.assertEqual(normal, sorted(normal))
        self.assertEqual([-value for value in reversed(normal)], normal)
        self.assertAlmostEqual(sum(value * value for value in normal) / len(normal) / ONE ** 2, 1.0, places=4)
        bridge = er.bridge_table(engine["bridge_table_weeks"])
        self.assertEqual((bridge[0], bridge[1]), (0, 0))  # no move of its own in a sourced week
        self.assertEqual(bridge[1:], sorted(bridge[1:]))
        self.assertLess(bridge[-1], ONE)


class Paths(unittest.TestCase):
    def test_knots(self):
        engine = MARKET.catalog["engine"]
        for key, definition in MARKET.assets.items():
            with self.subTest(asset=key):
                path = MARKET.path(key)
                self.assertEqual(path.knots[0].week, PATH_START)
                # The last knot is the last published figure: within a few weeks of the end of the pack.
                self.assertLess((MARKET.coverage_end - friday(path.knots[-1].week)).days, 35)
                for before, after in zip(path.knots, path.knots[1:]):
                    self.assertLess(before.week, after.week)
                    self.assertLessEqual(after.week - before.week, engine["max_knot_gap_weeks"])
                for knot in path.knots:
                    self.assertGreater(knot.level, 0)
                    self.assertGreater(knot.sigma, 0)
                    # Stored in a save: the whole part must stay below 2^31.
                    self.assertLess(knot.level // ONE, 2 ** 31)
                    build_baselines.literal(knot.level)
                    build_baselines.literal(knot.sigma)
                self.assertEqual(path.level(week_of(START)), definition["initial_millions"] * ONE)
                self.assertLess(path.fit, 1e-9)

    def test_sourced_weeks_and_averages(self):
        runs = [er.Engine(MARKET, fixed_seed=seed).run_weeks(START, MARKET.coverage_end) for seed in (11, 23)]
        lines, exact = fidelity_report.anchors(MARKET, runs)
        self.assertTrue(exact, "\n".join(lines))
        lines, worst = fidelity_report.averages(MARKET)
        self.assertLess(worst, 1e-6, "\n".join(lines))

    def test_volatility_follows_the_sources(self):
        runs = [er.Engine(MARKET, fixed_seed=seed * 97).run_weeks(START, MARKET.coverage_end) for seed in range(1, 21)]
        lines, inside = fidelity_report.volatility(MARKET, runs)
        self.assertTrue(inside, "\n".join(lines))


class Campaigns(unittest.TestCase):
    def test_same_seed_same_campaign(self):
        end = date(1953, 12, 31)
        first = er.Engine(MARKET, fixed_seed=5).run_weeks(START, end)
        self.assertEqual(first, er.Engine(MARKET, fixed_seed=5).run_weeks(START, end))
        other = er.Engine(MARKET, fixed_seed=6).run_weeks(START, end)
        self.assertNotEqual([row.close for row in first], [row.close for row in other])
        self.assertTrue(all(row.close > 0 for row in first))

    def test_daily_run_closes_on_the_weekly_target(self):
        end = date(1952, 12, 31)
        daily = er.Engine(MARKET, fixed_seed=9)
        daily.run(START, end)
        weekly = er.Engine(MARKET, fixed_seed=9).run_weeks(START, end)
        closes = {(row.week, row.slot): row.close for row in weekly}
        self.assertTrue(daily.records)
        for row in daily.records:
            self.assertEqual(row.close, closes[row.week, row.slot])

    def test_a_week_cut_short_by_29_february_still_closes(self):
        for leap in (date(1952, 2, 29), date(1980, 2, 29)):
            with self.subTest(day=leap):
                self.assertEqual(leap.weekday(), 4)
                engine = er.Engine(MARKET, fixed_seed=3)
                engine.run(date(leap.year, 2, 1), date(leap.year, 3, 15))
                week = [row for row in engine.records if row.week == week_of(leap)]
                self.assertEqual(len(week), len(MARKET.assets))
                for row in week:
                    self.assertEqual(row.day, er.game_day(leap) - 1)  # the last session is Thursday

    def test_record_only_prices_follow_the_record(self):
        rows = er.Engine(MARKET, fixed_seed=4, wiggle=False).run_weeks(START, date(1960, 12, 31))
        for row in rows:
            self.assertEqual((row.deviation, row.close), (0, er.round_price(row.level)))

    def test_shocks_strike_once_and_fade(self):
        week = week_of(date(1962, 10, 22))
        engine = er.Engine(MARKET, fixed_seed=8, wiggle=False, shocks={(week, None): ["world_war"]})
        rows = [row for row in engine.run_weeks(date(1962, 10, 1), date(1964, 12, 31)) if row.slot == 0]
        shock = MARKET.catalog["engine"]["shocks"]["world_war"]
        struck = next(row for row in rows if row.week == week)
        self.assertEqual(struck.persistent, fp.raw(str(shock["persistent"])))
        self.assertEqual(struck.transient, fp.raw(str(shock["transient"])))
        self.assertTrue(all(row.persistent == ONE and row.transient == 0 for row in rows if row.week < week))
        last = rows[-1]
        self.assertEqual(last.persistent, struck.persistent)  # the lasting part stays
        self.assertLess(abs(last.transient), abs(struck.transient) // 50)  # the passing part is all but gone


class Orders(unittest.TestCase):
    def test_cash_is_exact_over_many_orders(self):
        chooser = random.Random(1949)
        book = er.Portfolio(fp.raw("500"), 3)
        paid = 0  # millions that left the treasury, in counts
        owed = 0  # what the orders cost to the last thousandth
        for _ in range(400):
            slot = chooser.randrange(3)
            price = fp.raw(f"{chooser.uniform(5, 900):.3f}")
            rate = fp.raw(chooser.choice(["0.01", "0.005", "0.02", "0"]))
            lots = chooser.randint(1, 9)
            if book.lots[slot] and chooser.random() < 0.5:
                lots = -chooser.randint(1, book.lots[slot])
            cash = book.cash
            result, fill = book.order(slot, lots, price, rate)
            if result in (er.BOUGHT, er.SOLD):
                gross = fp.multiply(price, abs(lots) * ONE)
                owed += gross + fill.fee if lots > 0 else -(gross - fill.fee)
                paid += (cash - book.cash) * 1000
                self.assertEqual(fp.mod(fill.whole, ONE), 0)  # the treasury moves in whole millions
                self.assertTrue(0 <= book.carry < ONE)
                # Paid so far = owed so far + what is carried to the next order.
                self.assertEqual(paid, owed + book.carry)
            else:
                self.assertEqual(result, er.NO_CASH)
                self.assertEqual(cash, book.cash)
            self.assertGreaterEqual(book.cash, 0)
        self.assertEqual(sum(book.cost), book.cost_total)

    def test_refusals(self):
        book = er.Portfolio(fp.raw("1"), 2)
        price, rate = fp.raw("100"), fp.raw("0.01")
        self.assertEqual(book.order(0, 1, price, rate, venue_open=False)[0], er.VENUE_SHUT)
        self.assertEqual(book.order(0, 1, price, rate, in_default=True)[0], er.IN_DEFAULT)
        self.assertEqual(book.order(0, -1, price, rate)[0], er.NO_LOTS)
        self.assertEqual(book.order(0, 20, price, rate)[0], er.NO_CASH)  # 2,020 million against 1 billion
        self.assertEqual(book.order(0, 5, price, rate, gdp_limit=fp.raw("500"))[0], er.OVER_GDP_CAP)
        self.assertEqual(book.order(0, 5, price, rate, float_lots=30, lots_out=26)[0], er.OVER_ASSET_CAP)
        self.assertEqual(book.cash, fp.raw("1"))
        self.assertEqual(book.order(0, 5, price, rate, gdp_limit=fp.raw("505"), float_lots=30, lots_out=25)[0], er.BOUGHT)
        # A sale is never refused by a cap, a default or a full float.
        self.assertEqual(book.order(0, -5, price, rate, gdp_limit=0, float_lots=0, lots_out=99, in_default=True)[0], er.SOLD)

    def test_commissions_and_caps_from_the_catalogue(self):
        self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(date(1973, 12, 31))), fp.raw("0.01"))
        self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(date(1974, 1, 1))), fp.raw("0.02"))
        self.assertEqual(er.gdp_limit_factor(MARKET), fp.raw("100"))
        self.assertIsNone(er.float_lots(MARKET, "ibm-common"))
        self.assertGreaterEqual(er.float_lots(MARKET, "nyse-basket"), 1)


class ShippedFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build_baselines.outputs(MARKET)

    def test_shipped_files_match_the_data_pack(self):
        for path, content in self.files:
            with self.subTest(file=path.name):
                self.assertEqual(path.read_bytes().replace(b"\r\n", b"\n"), content)
        for path in build_baselines.RETIRED:
            self.assertFalse(path.exists(), path.name)

    def test_script_numbers_and_characters(self):
        for path, content in self.files:
            if path.suffix != ".txt":
                continue
            with self.subTest(file=path.name):
                text = content.decode("utf-8")
                self.assertTrue(text.isascii())
                # The game misreads a literal with more than five decimals.
                self.assertIsNone(re.search(r"\d\.\d{6,}", text))

    def test_localisation_has_no_stray_dollar(self):
        for path, content in self.files:
            if path.suffix != ".yml":
                continue
            text = content.decode("utf-8-sig")
            self.assertEqual(re.sub(r"\$[A-Za-z0-9_]+\$", "", text).count("$"), 0)
            self.assertTrue(text.startswith("l_english:"))

    def test_an_order_cuts_its_slot_before_any_table_reads_it(self):
        # An array takes the whole part of its index; the fee and cap tables compare the asset with
        # whole numbers. The first AI code passed a slot with a fraction and traded free of both.
        text = (build_baselines.EFFECTS / "CWIC_Stock_Market_Orders.txt").read_text(encoding="utf-8")
        order = text[text.index("cwic_stock_execute_order = {"):text.index("cwic_stock_fill_purchase = {")]
        cut = order.index("subtract_from_temp_variable = { cwic_stock_asset = cwic_stock_part }")
        self.assertLess(order.index("cwic_stock_part = { value = cwic_stock_asset mod = 1 }"), cut)
        self.assertLess(cut, order.index("^cwic_stock_asset"))
        self.assertLess(cut, order.index("cwic_stock_read_fee = yes"))
        tables = build_baselines.TABLES.read_text(encoding="utf-8")
        self.assertIn("check_variable = { cwic_stock_asset = 0 }", tables)


if __name__ == "__main__":
    unittest.main()
