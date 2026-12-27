"""The price path, the engine's reference and the files compiled from them."""

import codecs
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
            if "relative" in definition:
                continue  # a company share has knots of a ratio: test_relative_path.PackShares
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
                    if path.still is not None and knot.week <= path.still:
                        self.assertEqual(knot.sigma, 0)  # an official price: every campaign prints it
                    else:
                        self.assertGreater(knot.sigma, 0)
                    # Stored in a save: the whole part must stay below 2^31.
                    self.assertLess(knot.level // ONE, 2 ** 31)
                    build_baselines.literal(knot.level)
                    build_baselines.literal(knot.sigma)
                if "reference" not in definition:
                    self.assertEqual(path.level(week_of(START)), definition["initial_points"] * ONE)
                self.assertLess(path.fit, 1e-9)

    def test_sourced_weeks_and_averages(self):
        runs = [er.Engine(MARKET, fixed_seed=seed).run_weeks(START, MARKET.coverage_end) for seed in (11, 23)]
        lines, exact = fidelity_report.anchors(MARKET, runs)
        self.assertTrue(exact, "\n".join(lines))
        lines, worst = fidelity_report.averages(MARKET)
        self.assertLess(worst, 1e-6, "\n".join(lines))
        lines, exact = fidelity_report.company_shares(MARKET, runs)
        self.assertTrue(exact, "\n".join(lines))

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

    def test_friday_listing_agrees_with_the_daily_archive(self):
        start, end = date(1968, 1, 22), date(1968, 2, 10)
        daily = er.Engine(MARKET, fixed_seed=23).run(start, end)
        weekly = er.Engine(MARKET, fixed_seed=23).run_weeks(start, end)
        slot = MARKET.assets["sao-paulo-basket"]["slot"]
        def closes(rows):
            return [(r.week, r.close) for r in rows if r.slot == slot]

        self.assertEqual(closes(daily), closes(weekly))
        self.assertEqual([week for week, _ in closes(daily)],
                         [week_of(date(1968, 2, 2)), week_of(date(1968, 2, 9))])

    def test_a_week_cut_short_by_29_february_still_closes(self):
        for leap in (date(1952, 2, 29), date(1980, 2, 29)):
            with self.subTest(day=leap):
                self.assertEqual(leap.weekday(), 4)
                engine = er.Engine(MARKET, fixed_seed=3)
                engine.run(date(leap.year, 2, 1), date(leap.year, 3, 15))
                week = [row for row in engine.records if row.week == week_of(leap)]
                self.assertEqual(len(week), len(MARKET.listings(leap)))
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
    """The dealing of a state fund, from and into its own cash. test_fund_book.py runs the script against it."""

    def test_the_funds_cash_is_exact_over_many_orders(self):
        chooser = random.Random(1949)
        start = fp.raw("3000")
        book = er.Portfolio(start, 3)
        owed, seen = 0, set()  # what the orders cost to the last decimal
        for _ in range(400):
            slot = chooser.randrange(3)
            price = fp.raw(f"{chooser.uniform(5, 900):.3f}")
            rate = fp.raw(chooser.choice(["0.01", "0.005", "0.02", "0"]))
            lots = chooser.randint(1, 9)
            if book.lots[slot] and chooser.random() < 0.4:
                lots = -chooser.randint(1, book.lots[slot])
            k = fp.raw(f"{chooser.uniform(3, 24):.5f}")
            result, fill = book.order(slot, lots, price, rate, k)
            seen.add(result)
            if result in (er.BOUGHT, er.SOLD):
                gross = fp.multiply(er.unit_price(price, k), abs(lots) * ONE)
                self.assertEqual(fill.gross, gross)
                owed += gross + fill.fee if lots > 0 else -(gross - fill.fee)
            self.assertEqual(book.cash, start - owed)
            self.assertGreaterEqual(book.cash, 0)
        self.assertEqual(seen, {er.BOUGHT, er.SOLD, er.NO_CASH})
        self.assertEqual(sum(book.cost), book.cost_total)

    def test_refusals(self):
        book = er.Portfolio(fp.raw("1000"), 2)
        price, rate, k = fp.raw("500"), fp.raw("0.01"), fp.raw("20")
        self.assertEqual(book.order(0, 1, price, rate, k, venue_open=False)[0], er.VENUE_SHUT)
        self.assertEqual(book.order(0, 1, price, rate, k, in_default=True)[0], er.IN_DEFAULT)
        self.assertEqual(book.order(0, -1, price, rate, k)[0], er.NO_LOTS)
        self.assertEqual(book.order(0, 20, price, rate, k)[0], er.NO_CASH)  # 2,020 thousandths against 1,000
        self.assertEqual(book.order(0, 5, price, rate, k, gdp_limit=fp.raw("500"))[0], er.OVER_GDP_CAP)
        self.assertEqual(book.order(0, 5, price, rate, k, float_lots=30, lots_out=26)[0], er.OVER_ASSET_CAP)
        self.assertEqual(book.cash, fp.raw("1000"))
        self.assertEqual(book.order(0, 5, price, rate, k, gdp_limit=fp.raw("505"), float_lots=30, lots_out=25)[0], er.BOUGHT)
        self.assertEqual(book.cash, fp.raw("495"))
        # A sale is never refused by a cap, a default or a full float.
        self.assertEqual(book.order(0, -5, price, rate, k, gdp_limit=0, float_lots=0, lots_out=99, in_default=True)[0], er.SOLD)
        self.assertEqual(book.cash, fp.raw("990"))

    def test_migration_preserves_value_and_pays_unlisted_holdings(self):
        quotes, k = [fp.raw("123.456"), fp.raw("94.001")], fp.raw("20.17")
        lots, cost = [31, 4], [fp.raw("1800"), fp.raw("390")]
        before = sum(n * q for n, q in zip(lots, quotes))
        kept, basis, realised, whole, part = er.migrate_lots(lots, cost, quotes, k, unlisted={1})
        worth = sum(fp.multiply(n * ONE, er.unit_price(q, k)) for n, q in zip(kept, quotes))
        self.assertEqual(whole + part + worth, before)
        self.assertEqual((kept[1], basis[1]), (0, 0))
        self.assertEqual(realised, whole + part - (sum(cost) - sum(basis)))
        self.assertTrue(0 <= part < ONE)
        self.assertEqual(fp.mod(whole, ONE), 0)

    def test_settlement_products_fit_the_native_signed_intermediate(self):
        largest_unit = er.unit_price(er.LARGEST_PRICE, er.LARGEST_K)
        for a, b in [(er.LARGEST_PRICE // 100, er.LARGEST_K),
                     (largest_unit, er.LARGEST_ORDER * ONE),
                     (er.LARGEST_GROSS, er.LARGEST_RATE),
                     (fp.multiply(er.LARGEST_GROSS, er.LARGEST_RATE), 1000 * ONE)]:
            self.assertLessEqual(a * b, (1 << 63) - 1)
            self.assertEqual(fp.multiply(a, b), a * b // ONE)

    def test_size_and_uninitialised_conversion_refusals(self):
        book = er.Portfolio(fp.raw("50000000"), 1)
        for lots, quote, k, reason in [(1, ONE, 0, er.VENUE_SHUT),
                                       (1001, ONE, ONE, er.TOO_LARGE),
                                       (1000, er.LARGEST_PRICE, er.LARGEST_K, er.TOO_LARGE)]:
            self.assertEqual(book.order(0, lots, quote, er.LARGEST_RATE, k)[0], reason)
        self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(date(1980, 1, 1)), False), 0)

    def test_commissions_and_caps_from_the_catalogue(self):
        for day, rate in ((date(1974, 4, 30), "0.01"), (date(1974, 5, 1), "0.02"), (date(1984, 3, 12), "0.01"),
                          (date(1986, 10, 27), "0.005")):
            self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(day)), fp.raw(rate), day)
        self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(date(1974, 5, 1)), False), 0)
        # A market rule of the host's own takes the place of the record's charge, each side by itself.
        rule = (fp.raw("0.03"), fp.raw("0.001"))
        for buying in (True, False):
            self.assertEqual(er.fee_rate(MARKET, "london-basket", er.game_day(date(1974, 5, 1)), buying, rule=rule), rule[not buying])
        self.assertEqual(er.gdp_limit_factor(MARKET), fp.raw("100"))
        self.assertGreater(er.float_lots(MARKET, "ibm-common"), 0)
        self.assertGreaterEqual(er.float_lots(MARKET, "nyse-basket"), 1)


# Comments and quoted UI text (including escaped quotes) can contain braces or long decimals.
SCRIPT_TOKENS = re.compile(
    r'#[^\n]*|"(?:\\.|[^"\\\n])*"|(?P<brace>[{}])|(?P<quote>")|(?P<number>(?<![\w.])[+-]?\d*\.\d{6,}(?![\w.]))'
)


def check_script(text):
    openings = []
    for match in SCRIPT_TOKENS.finditer(text):
        if match.lastgroup is None:
            continue
        if match[0] == "{":
            openings.append(match.start())
        elif match[0] == "}" and openings:
            openings.pop()
        else:
            line = text.count("\n", 0, match.start()) + 1
            if match.lastgroup == "number":
                raise ValueError(f"line {line}: more than five decimal places in {match[0]}")
            raise ValueError(f"line {line}: unmatched {match[0]}")
    if openings:
        line = text.count("\n", 0, openings[-1]) + 1
        raise ValueError(f"line {line}: unclosed block")


class ShippedFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build_baselines.outputs(MARKET)

    def test_shipped_files_match_the_data_pack(self):
        for path, content in self.files:
            with self.subTest(file=path.name):
                self.assertTrue(build_baselines.matches(path, content), f"Regenerate {path.name}")
        for path in build_baselines.RETIRED:
            self.assertFalse(path.exists(), path.name)
        self.assertEqual(build_baselines.stale_art(self.files), [])

    def test_generated_text_encodings_and_line_endings(self):
        for path, _ in self.files:
            if path.suffix in build_baselines.BINARY:
                continue
            with self.subTest(file=path.name):
                data = path.read_bytes()
                self.assertIsNone(re.search(rb"(?<!\r)\n|\r(?!\n)", data), "expected CRLF")
                if path.suffix == ".txt":
                    self.assertTrue(data.isascii())
                elif path.suffix == ".yml":
                    self.assertTrue(data.startswith(codecs.BOM_UTF8), "missing UTF-8 BOM")

    def test_script_blocks_and_numeric_precision(self):
        mod = build_baselines.MOD
        paths = [
            *(mod / "common").glob("*/CWIC_Stock_Market*.txt"),
            *(mod / "common/decisions/categories").glob("CWIC_Stock_Market*.txt"),
            *(mod / "events").glob("CWIC_Stock_Market*.txt"),
            *(mod / "interface").glob("CWIC_Stock_Market*.gui"),
            *(mod / "interface").glob("CWIC_Stock_Market*.gfx"),
        ]
        for path in paths:
            with self.subTest(file=str(path.relative_to(mod))):
                check_script(path.read_text(encoding="utf-8-sig"))

    def test_script_lint_ignores_comments_and_quoted_text_only(self):
        check_script('value = { amount = -0.12345 text = "0.123456 }" } # {')
        for invalid in ("} {", "x = {", 'log = "unfinished', "x = -0.123456", "x = .123456"):
            with self.subTest(script=invalid), self.assertRaises(ValueError):
                check_script(invalid)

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
        order = text[text.index("cwic_stock_price_order = {"):text.index("cwic_stock_fill_purchase = {")]
        cut = order.index("subtract_from_temp_variable = { cwic_stock_asset = cwic_stock_part }")
        self.assertLess(order.index("cwic_stock_part = { value = cwic_stock_asset mod = 1 }"), cut)
        self.assertLess(cut, order.index("^cwic_stock_asset"))
        self.assertLess(cut, order.index("cwic_stock_read_fee = yes"))
        tables = build_baselines.TABLES.read_text(encoding="utf-8")
        self.assertIn("check_variable = { cwic_stock_asset = 0 }", tables)


if __name__ == "__main__":
    unittest.main()
