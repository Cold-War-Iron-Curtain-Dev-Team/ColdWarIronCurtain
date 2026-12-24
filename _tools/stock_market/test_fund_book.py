"""The dealing of a state fund and the closing of the books of older campaigns, script against reference.

The shipped steps (CWIC_Stock_Market_Orders.txt, _Migration.txt) run in the fixed-point country fixture and are
compared with engine_reference.Portfolio and close_book value by value; planted faults show the comparison sees.
"""
import random
import unittest
from datetime import date

import engine_reference as er
import fixedpoint as fp
import fixture
from content_harness import COMMON, ONE, Country, parse, scripts
from history_path import game_day
from market_data import MarketData

MARKET = MarketData()
START = date(1949, 5, 23)
FILES = {"orders": COMMON / "scripted_effects/CWIC_Stock_Market_Orders.txt",
         "migration": COMMON / "scripted_effects/CWIC_Stock_Market_Migration.txt"}
SLOTS = {asset["slot"]: key for key, asset in MARKET.assets.items()}
BASKETS = (0, 1, 3, 4, 5)                  # New York, Tokyo, London, Bombay, Johannesburg


def plant(country, file, old, new=""):
    """Put a fault into one shipped step of the country's own copy."""
    text = FILES[file].read_text(encoding="utf-8")
    assert old in text, old
    country.effects.update({key: value for key, _, value in parse(text.replace(old, new, 1))})


class Dealing(unittest.TestCase):
    def play(self, change=None, rounds=250):
        """Random orders in five exchange baskets, some past a cap, in default or at a closed venue. Returns
        the first difference between the script and the reference, and the results met."""
        rng = random.Random(1953)
        c = Country(MARKET)
        if change:
            change(c)
        c.saved["cwic_st_fund_cash"] = fp.raw("2000")
        c.saved["grossdomesticproduct"] = fp.raw("32")   # the cap at cost: 3,200 thousandths
        treasury = c.saved["currentMoney"]
        book = er.Portfolio(fp.raw("2000"), len(c.array("quote")))
        out, seen = [0] * len(c.array("quote")), set()
        for step in range(rounds):
            slot = rng.choice(BASKETS)
            price, k = fp.raw(f"{rng.uniform(20, 900):.3f}"), fp.raw(f"{rng.uniform(4, 22):.5f}")
            c.array("quote")[slot] = price
            c.market(k=f"{k / ONE:.5f}")
            lots = rng.choice((rng.randint(1, 14), rng.randint(1, 14), 1001, 1000))
            if book.lots[slot] and rng.random() < 0.45:
                lots = -rng.randint(1, book.lots[slot] + 1)
            default, shut, full = (rng.random() < 0.06 for _ in range(3))
            (c.flags.add if default else c.flags.discard)("CWIC_DEFAULTED")
            limit = er.float_lots(MARKET, SLOTS[slot])
            if full and limit is not None:
                c.array("lots_out")[slot] = out[slot] = limit * ONE
            host = c.array("host")[slot]
            (c.closed.add if shut else c.closed.discard)(host)
            rate = er.fee_rate(MARKET, SLOTS[slot], game_day(START), lots > 0)
            code, fill = book.order(slot, lots, price, rate, k, fp.multiply(fp.raw("32"), er.gdp_limit_factor(MARKET)),
                                    limit, out[slot] // ONE, not shut, default)
            done = code in (er.BOUGHT, er.SOLD)
            if done:
                out[slot] += lots * ONE
            c.temp.clear()
            c.temp.update(cwic_stock_asset=slot * ONE, cwic_stock_order=lots * ONE)
            c.run("cwic_stock_execute_order")
            c.closed.discard(host)
            seen.add(code)
            got = [c.saved.get("cwic_st_fund_cash"), c.saved.get("cwic_stock_cost_total", 0), c.saved.get("cwic_stock_realised", 0),
                   c.saved.get("cwic_stock_fees_paid", 0), c.arrays["cwic_stock_lots"][slot], c.arrays["cwic_stock_cost"][slot],
                   c.array("lots_out")[slot], *(c.arrays["cwic_stock_order_" + key][slot] for key in ("result", "lots", "amount", "fee", "cash"))]
            want = [book.cash, book.cost_total, book.realised, book.fees, book.lots[slot] * ONE, book.cost[slot], out[slot],
                    code * ONE, abs(lots) * ONE, price, fill.fee if done else 0,
                    fp.divide(abs(fill.cash), er.THOUSAND) if done else 0]
            if got != want or c.saved["currentMoney"] != treasury:
                return (step, got, want), seen
        return None, seen

    def test_every_order_equals_the_reference_and_none_touches_the_treasury(self):
        fault, seen = self.play()
        self.assertIsNone(fault)
        self.assertEqual(seen, {er.BOUGHT, er.NO_CASH, er.IN_DEFAULT, er.VENUE_SHUT, er.NO_LOTS, er.SOLD, er.OVER_GDP_CAP,
                                er.OVER_ASSET_CAP, er.TOO_LARGE})

    def test_planted_faults_are_seen(self):
        for name, old, new in (
                ("a commission not charged", "subtract_from_variable = { cwic_st_fund_cash = cwic_stock_cost_now }",
                 "subtract_from_variable = { cwic_st_fund_cash = cwic_stock_gross }"),
                ("the fund spends what it has not", "check_variable = { cwic_stock_cost_now > cwic_st_fund_cash }",
                 "check_variable = { cwic_stock_cost_now > 900000 }"),
                ("a sale paid gross", "add_to_variable = { cwic_st_fund_cash = cwic_stock_net }",
                 "add_to_variable = { cwic_st_fund_cash = cwic_stock_gross }"),
                ("the cap not kept", "check_variable = { cwic_stock_cost_after > cwic_stock_gdp_limit }", "always = no"),
                ("the float not given back", "subtract_from_variable = { global.cwic_stock_lots_out^cwic_stock_asset = cwic_stock_count }", "")):
            with self.subTest(fault=name):
                self.assertIsNotNone(self.play(lambda c, old=old, new=new: plant(c, "orders", old, new))[0])

    def test_nothing_is_sold_or_bought_with_the_market_off(self):
        c = Country(MARKET)
        c.saved["cwic_st_fund_cash"] = 1000 * ONE
        c.economy = False
        c.temp.update(cwic_stock_asset=0, cwic_stock_order=ONE)
        c.run("cwic_stock_execute_order")
        self.assertNotIn("cwic_stock_lots", c.arrays)


# (slot, 1 call or -1 put, strike, contracts, cost in thousandths)
OPTIONS = [(0, 1, "90.5", 2, "3.25"), (2, -1, "60", 3, "11.7"), (2, 1, "75", 1, "2.4"), (3, -1, "110.125", 5, "8")]
LOTS = {0: (31, "640.5"), 2: (7, "66.123"), 6: (0, "0"), 1: (12, "250")}
QUOTES = {0: "104.373", 1: "88.001", 2: "51.249", 3: "97.77"}
LEFT = ("cwic_stock_pending", "cwic_stock_report_slot", "cwic_opt_asset", "cwic_opt_type", "cwic_opt_strike", "cwic_opt_expiry",
        "cwic_opt_contracts", "cwic_opt_cost", "cwic_opt_mark", "cwic_sc_receipt", "global.cwic_stock_held", "global.cwic_stock_opt_ncdf")


def old_book(ai=False, shares=True, options=True):
    """A campaign of engine 4: shares, open options, a queued order and the tables of the options engine."""
    c = Country(MARKET)
    c.ai = ai
    c.market(engine=4, k="13.37123")
    c.run("cwic_stock_init_portfolio")
    for slot, quote in QUOTES.items():
        c.array("quote")[slot] = fp.raw(quote)
    for slot, (lots, cost) in LOTS.items() if shares else ():
        c.arrays["cwic_stock_lots"][slot], c.arrays["cwic_stock_cost"][slot] = lots * ONE, fp.raw(cost)
        c.array("lots_out")[slot] = (lots + 4) * ONE
    c.saved.update(cwic_stock_cost_total=sum(c.arrays["cwic_stock_cost"]), cwic_stock_carry=fp.raw("0.41237"),
                   cwic_stock_realised=9 * ONE, cwic_stock_fees_paid=2 * ONE)
    if options:
        for key, cells in zip(("asset", "type", "strike", "contracts", "cost"), zip(*OPTIONS)):
            c.arrays["cwic_opt_" + key] = [fp.raw(str(v)) for v in cells]
        c.arrays["cwic_opt_expiry"] = [230 * ONE] * len(OPTIONS)
        c.arrays["cwic_opt_mark"] = [ONE] * len(OPTIONS)
        c.flags.add("cwic_opt_has_positions")
    c.arrays.update({"cwic_stock_pending": [0, 3 * ONE], "cwic_stock_report_slot": [ONE], "cwic_sc_receipt": [ONE],
                     "global.cwic_stock_held": [ONE], "global.cwic_stock_opt_ncdf": [ONE, 2 * ONE]})
    c.flags.update({"cwic_stock_pending_orders", "cwic_stock_screen_options"})
    return c


class Closing(unittest.TestCase):
    """A campaign of engine 4 moves to engine 5: everything a government holds is paid out, once."""

    def close(self, c):
        k = c.saved["global.cwic_stock_k"]
        lots, cost = [v // ONE for v in c.arrays["cwic_stock_lots"]], list(c.arrays["cwic_stock_cost"])
        options = [(slot // ONE, kind // ONE, strike, count // ONE, paid) for slot, kind, strike, count, paid in zip(
            *(c.arrays.get("cwic_opt_" + key, []) for key in ("asset", "type", "strike", "contracts", "cost")))]
        want = er.close_book(lots, cost, options, c.array("quote"), k, c.saved["cwic_stock_carry"])
        money = c.saved["currentMoney"]
        c.run("cwic_stock_migrate_five")
        return want, money

    def test_every_position_is_paid_once_at_the_quote(self):
        for shares, options in ((True, True), (True, False), (False, True), (False, False)):
            with self.subTest(shares=shares, options=options):
                c = old_book(shares=shares, options=options)
                floats = [v - n for v, n in zip(c.array("lots_out"), c.arrays["cwic_stock_lots"])]
                (whole, gain, closed), money = self.close(c)
                self.assertEqual(c.saved["currentMoney"] - money, fp.divide(whole, er.THOUSAND))
                self.assertEqual(c.saved["cwic_stock_closed_gain"], fp.divide(gain, er.THOUSAND))
                self.assertEqual(c.saved["cwic_stock_closed_positions"], closed * ONE)
                self.assertEqual(closed, 3 * shares + 4 * options)
                self.assertEqual(whole > 0, shares or options)
                self.assertEqual(c.events, [5] if closed else [])
                self.assertEqual(c.array("lots_out"), floats)
                self.assertEqual(set(c.arrays["cwic_stock_lots"]) | set(c.arrays["cwic_stock_cost"]), {0})
                self.assertEqual([c.saved[k] for k in ("cwic_stock_cost_total", "cwic_stock_realised", "cwic_stock_fees_paid")], [0] * 3)
                for name in LEFT:
                    self.assertFalse(c.arrays.get(name), name)
                self.assertNotIn("cwic_stock_carry", c.saved)
                self.assertFalse(c.flags & {"cwic_opt_has_positions", "cwic_stock_pending_orders", "cwic_stock_screen_options"})
                self.assertEqual(c.saved["global.cwic_stock_engine"], er.ENGINE * ONE)
                # The next market day finds engine 5 and pays nothing again.
                money = c.saved["currentMoney"]
                c.effects.update(cwic_stock_read_k=[], cwic_stock_fill_tables=[])
                c.run("cwic_stock_prepare_day")
                self.assertEqual((c.saved["currentMoney"], len(c.events)), (money, bool(closed)))

    def test_an_ai_government_gets_the_money_and_no_report(self):
        c = old_book(ai=True)
        _, money = self.close(c)
        self.assertGreater(c.saved["currentMoney"], money)
        self.assertEqual(c.events, [])

    def test_planted_faults_are_seen(self):
        for name, old, new in (
                ("puts paid as calls", "multiply = cwic_opt_type^cwic_opt_row max = 0", "max = 0"),
                ("a worthless contract costs money", " max = 0 } }", " } }"),
                ("the carried part lost", "cwic_stock_due = cwic_stock_carry", "cwic_stock_due = 0"),
                ("shares not paid", "add_to_temp_variable = { cwic_stock_due = cwic_stock_gross }", ""),
                ("the float kept", "subtract_from_variable = { global.cwic_stock_lots_out^cwic_stock_asset = cwic_stock_lots^cwic_stock_asset }", "")):
            with self.subTest(fault=name):
                c = old_book()
                plant(c, "migration", old, new)
                c.saved["cwic_stock_carry"] = fp.raw("0.99999")
                floats = [v - n for v, n in zip(c.array("lots_out"), c.arrays["cwic_stock_lots"])]
                (whole, gain, closed), money = self.close(c)
                self.assertFalse(c.saved["currentMoney"] - money == fp.divide(whole, er.THOUSAND) and c.array("lots_out") == floats)

    def test_the_first_engines_book_comes_through_every_step(self):
        """Engine 0 to 5 in one day: the lots of the first engine keep their value, then all is paid out."""
        c = Country(MARKET)
        c.market(engine=2, k="20.17")
        c.run("cwic_stock_init_portfolio")
        c.array("quote")[0] = fp.raw("123.456")
        c.arrays["cwic_stock_lots"][0], c.arrays["cwic_stock_cost"][0] = 31 * ONE, fp.raw("1800")
        c.saved.update(cwic_stock_cost_total=fp.raw("1800"), cwic_stock_carry=0)
        c.effects.update(cwic_stock_read_k=[], cwic_stock_fill_tables=[])
        money = c.saved["currentMoney"]
        c.run("cwic_stock_prepare_day")
        self.assertEqual(c.saved["global.cwic_stock_engine"], er.ENGINE * ONE)
        lots, cost, _, whole, part = er.migrate_lots([31], [fp.raw("1800")], [fp.raw("123.456")], fp.raw("20.17"))
        rest, _, _ = er.close_book(lots, cost, [], [fp.raw("123.456")], fp.raw("20.17"), part)
        self.assertEqual(c.saved["currentMoney"] - money, fp.divide(whole, er.THOUSAND) + fp.divide(rest, er.THOUSAND))
        # All of the old book's worth but the last part of a thousandth reaches the treasury.
        self.assertEqual((whole + rest) // ONE, 31 * fp.raw("123.456") // ONE)


class GameFixture(unittest.TestCase):
    """Parts A and G of the game fixture, run here on the shipped scripts and read by their own checks."""

    def play(self, part, function, change=None):
        c = Country(MARKET)
        c.effects.update(scripts("scripted_effects", "Knots"))
        source = next(text for name, text in fixture.render(MARKET).items() if "scripted_effects" in name)
        c.effects.update({key: value for key, _, value in parse(source) if key != "cwic_fx_run"})
        if change:
            change(c)
        c.execute(parse(source.split(f'log = "CWIC_FX;begin;{part}"')[1].split(f'log = "CWIC_FX;end;{part}"')[0]))
        report = fixture.Report()
        function(MARKET, [line.split(";") for line in c.logs], report)
        return [name for name, passed, _ in report.rows if not passed], len(report.rows)

    def test_the_parts_pass_their_own_checks(self):
        self.assertEqual(self.play("A", fixture.check_orders), ([], 6))
        self.assertEqual(self.play("G", fixture.check_closing), ([], 2))

    def test_their_checks_see_a_fault(self):
        self.assertTrue(self.play("A", fixture.check_orders, lambda c: plant(
            c, "orders", "add_to_variable = { cwic_st_fund_cash = cwic_stock_net }", "add_to_variable = { cwic_st_fund_cash = cwic_stock_gross }"))[0])
        self.assertTrue(self.play("G", fixture.check_closing, lambda c: plant(c, "migration", "set_variable = { global.cwic_stock_engine = 5 }"))[0])


if __name__ == "__main__":
    unittest.main()
