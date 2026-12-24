"""Public API acceptance tests against the shipped scripts and independent reference."""
import re
import unittest
from copy import deepcopy
from datetime import date, timedelta
from unittest.mock import Mock

import build_catalog
import engine_reference as er
import fixedpoint as fp
import fixture
import fixture_content
from content_harness import (
    API,
    COMMON,
    CONSTANTS,
    EFFECTS,
    HERE,
    ONE,
    TRIGGERS,
    Country,
    get,
    parse,
    scripts,
)
from history_path import game_day, week_of
from issuers import runtime_assets
from market_data import MarketData

MARKET = MarketData()
START = date(1949, 5, 23)
IBM = "constant:cwic_stock_id.ibm"
NYSE = "constant:cwic_stock_id.nyse"


def snapshot(c):
    return deepcopy((c.saved, c.arrays, c.flags, c.global_flags))


class ContentAPI(unittest.TestCase):
    def setUp(self):
        self.c = Country(MARKET)

    def test_catalogue_is_append_only_and_ids_are_distinct_from_rows(self):
        ids = ["nyse", "tokyo", "ibm", "london", "bombay", "johannesburg", "saopaulo", "ge", "ford"]
        for n, name in enumerate(ids, 1):
            self.assertEqual(CONSTANTS["constant:cwic_stock_id." + name], n * ONE)
        assets = scripts("script_constants", "API")["cwic_stock_id"]
        self.assertCountEqual(
            [(name, value) for name, _, value in assets if name != "schema"],
            [(asset["ui_key"].lower(), str(asset["slot"] + 1)) for asset in runtime_assets(MARKET.catalog)],
        )
        pack = deepcopy(MARKET)
        pack.assets["example"] = dict(pack.assets["ibm-common"], ui_key="Example", slot=len(ids))
        listing = next(x for x in pack.catalog["listings"] if x["asset"] == "ibm-common")
        pack.catalog["listings"].append(dict(listing, asset="example"))
        with self.assertRaisesRegex(ValueError, "consecutive"):
            dict(build_catalog.render_catalog(pack, COMMON.parent))

    def test_id_validation_precedes_every_array_access(self):
        c = self.c
        before = snapshot(c)
        self.assertEqual(c.call("submit_order", lots=1), 15)
        for asset in (0, -1, 1.5, 7.1, len(runtime_assets(MARKET.catalog)) + 1, 400):
            c.inputs(asset=asset, temporary_change=-0.1)
            for effect in ("read_asset", "read_order", "read_position", "read_history", "preview_order",
                           "submit_order", "shock_asset"):
                self.assertEqual(c.call(effect), 15, (asset, effect))
            for name in ("has_position", "has_minimum_lots", "is_listed", "venue_open", "trading_open",
                         "price_above", "price_below", "can_submit_order", "has_pending_order"):
                self.assertFalse(c.check(name), (asset, name))
        for qty in (0, 1.1, -0.5, -1001, 1001):
            self.assertEqual(c.call("submit_order", asset=NYSE, lots=qty), 9)
            self.assertFalse(c.check("can_submit_order"))
        self.assertEqual(snapshot(c), before)

    def test_market_gates_disable_writes_and_clear_results(self):
        c = self.c
        c.call("read_asset", asset=NYSE)
        before = snapshot(c)
        for economy, rule, code in [(False, "ENABLED", 13), (True, "DISABLED", 13), (True, "ENABLED", 14)]:
            c.economy, c.rules["CWIC_stock_market"] = economy, rule
            if code == 14:
                c.market(engine=2)
                before = snapshot(c)
            for name in EFFECTS:
                if name.startswith(API):
                    self.assertEqual(c.call(name[len(API):], lots=2, temporary_change=0.2), code, name)
                    self.assertEqual(c.out("ok"), 0)
            self.assertFalse(c.check("ready"))
            self.assertEqual(c.out("price"), 0)
            self.assertEqual(snapshot(c), before)
        c.market(engine=er.ENGINE, k=0)
        self.assertEqual(c.call("read_asset"), 14)

    def test_listing_boundaries_and_suspended_venue(self):
        for day, asset in [(date(1949, 5, 16), 2), (date(1968, 2, 2), 7)]:
            early = Country(MARKET, day - timedelta(days=1))
            self.assertEqual(early.call("read_asset", asset=asset), 16)
            self.assertEqual(early.call("shock_asset", temporary_change=0.1), 16)
            self.assertEqual(early.call("submit_order", lots=1), 16)
            current = Country(MARKET, day)
            self.assertTrue(current.check("is_listed", asset=asset))
            self.assertTrue(current.check("trading_open"))
        c = self.c
        del c.arrays["global.cwic_stock_listed_slots"]  # No screen cache in an older save.
        self.assertTrue(c.check("host_has_listings"))
        c.closed.add(c.tags["USA"])
        self.assertEqual(c.call("read_asset", asset=NYSE), 0)
        self.assertEqual(c.out("open"), 0)
        self.assertEqual(c.out("price"), 100 * ONE)
        self.assertFalse(c.check("venue_open"))
        self.assertFalse(c.check("trading_open"))
        self.assertEqual(c.call("submit_order", lots=1), 4)
        self.assertEqual(c.call("read_order"), 21)

    def test_quotes_directional_fees_and_capacity(self):
        c = Country(MARKET, date(1980, 1, 1))
        for key, asset in MARKET.assets.items():
            slot = asset["slot"]
            c.array("prior_close")[slot] = 100 * ONE
            c.array("quote")[slot] = fp.raw("82.123")
            c.array("lots_out")[slot] = 2 * ONE
            self.assertEqual(c.call("read_asset", asset=slot + 1), 0)
            self.assertTrue(c.check("price_above", threshold=82))
            self.assertTrue(c.check("price_below", threshold=83))
            self.assertEqual(c.out("week_change_pct"), fp.raw("-17.877"))
            rates = er.fee_rates(MARKET, key, game_day(date(1980, 1, 1)))
            self.assertEqual([c.out(k + "_fee_pct") for k in ("buy", "sell")], [r * 100 for r in rates])
            cap = er.float_lots(MARKET, key)
            self.assertEqual(c.out("float_room"), (cap - 2 if cap is not None else -1) * ONE)

    def test_archive_offsets_missing_weeks_and_chunk_boundary(self):
        c = self.c
        self.assertEqual(c.call("read_history", asset=IBM), 20)
        c.market(history_count=515)
        c.array("archive_first")[2] = ONE
        for i in range(515):
            c.arrays.setdefault(f"global.cwic_stock_archive_date_{i // 512}", []).append((200 + i) * ONE)
            if i:
                chunk = (i - 1) // 512
                c.arrays.setdefault(f"global.cwic_stock_archive_close_2_{chunk}", []).append(i * ONE if i < 514 else 0)
                c.arrays.setdefault(f"global.cwic_stock_archive_return_2_{chunk}", []).append(-i * ONE)
        before = snapshot(c)
        for ago in (1, 2, 3, 513):
            self.assertEqual(c.call("read_history", weeks_ago=ago), 0)
            expected = (514 - ago) * ONE
            self.assertEqual((c.out("close"), c.out("return_pct"), c.out("date")),
                             (expected, -expected, 200 * ONE + expected))
        for ago in (0, 514, 515, -1, 0.5):
            self.assertEqual(c.call("read_history", weeks_ago=ago), 20)
            self.assertEqual([c.out(k) for k in ("observed", "date", "close", "return_pct")], [0] * 4)
        self.assertEqual(snapshot(c), before)

    def test_empty_reads_and_preview_allocate_nothing(self):
        c = self.c
        before = snapshot(c)
        self.assertEqual(c.call("read_position", asset=IBM), 0)
        self.assertEqual(c.call("read_portfolio"), 0)
        self.assertFalse(c.check("has_portfolio"))
        self.assertFalse(c.check("has_options"))
        self.assertEqual(c.out("total_value"), 0)
        self.assertEqual(c.call("preview_order", lots=10), er.BOUGHT)
        self.assertEqual(c.out("executed"), 0)
        self.assertEqual(c.call("preview_order", lots=-1), er.NO_LOTS)
        self.assertEqual(c.out("cash_change"), 0)
        self.assertEqual(snapshot(c), before)

    def test_preview_and_fills_match_the_fixed_point_order_book(self):
        c = self.c
        cash = c.saved["currentMoney"]
        book = er.Portfolio(cash, 7)
        c.flags.update(["cwic_stock_screen_open", "cwic_stock_screen_options"])
        for lots, price in [(11, "50.123"), (4, "49.002"), (-6, "60.811"), (-9, "47.101")]:
            c.array("quote")[2] = fp.raw(price)
            rate = er.fee_rate(MARKET, "ibm-common", game_day(START), lots > 0)
            result, fill = book.order(2, lots, fp.raw(price), rate, 20 * ONE)
            self.assertTrue(c.check("can_submit_order", asset=IBM, lots=lots))
            for method in ("preview_order", "submit_order", "read_order"):
                self.assertEqual(c.call(method), result)
                self.assertEqual(c.out("order_lots"), lots * ONE)
                self.assertEqual(c.out("cash_change"), fp.divide(fill.whole, er.THOUSAND))
                self.assertEqual(c.out("commission"), fp.divide(fill.fee, er.THOUSAND))
                self.assertEqual(c.out("executed"), 0 if method == "preview_order" else ONE)
            self.assertEqual(c.saved["currentMoney"], book.cash)
            self.assertEqual(c.saved["cwic_stock_carry"], book.carry)
            self.assertEqual(c.saved["cwic_stock_realised"] if lots < 0 else 0, book.realised)
            self.assertEqual(c.arrays["cwic_stock_lots"][2], book.lots[2] * ONE)
            self.assertEqual(c.check("has_minimum_lots", min_lots=10), book.lots[2] >= 10)
            self.assertEqual(c.check("has_portfolio"), bool(book.lots[2]))
            c.call("read_position")
            self.assertEqual(c.out("position_cost"), fp.divide(book.cost[2], er.THOUSAND))
        self.assertEqual(c.refresh, ["cwic_stock_screen_refresh", "cwic_stock_screen_refresh_options"] * 4)

    def test_refusals_default_selling_and_ai_rule(self):
        c = self.c
        self.assertEqual(c.call("submit_order", asset=NYSE, lots=1), 1)
        c.flags.add("CWIC_DEFAULTED")
        self.assertEqual(c.call("submit_order"), 3)
        self.assertEqual(c.call("submit_order", lots=-2), 5)
        self.assertEqual(c.call("submit_order", lots=-1), 6)
        c.flags.clear()
        c.ai = True
        c.rules["CWIC_stock_market"] = "NO_AI"
        self.assertFalse(c.check("can_submit_order", lots=1))
        self.assertEqual(c.call("submit_order"), 18)
        c.ai = False
        c.saved["currentMoney"] = 0
        self.assertTrue(c.check("can_submit_order"))
        self.assertEqual(c.call("preview_order"), 2)
        self.assertEqual(c.call("submit_order"), 2)
        self.assertEqual(c.out("ok"), 0)
        self.assertEqual(c.out("cash_change"), 0)
        self.assertEqual(c.call("read_order"), 2)
        self.assertEqual(c.out("ok"), ONE)
        c.saved["currentMoney"] = ONE
        c.saved["cwic_opt_cost_total"] = 50000 * ONE
        self.assertEqual(c.call("submit_order"), 7)
        c.saved["cwic_opt_cost_total"] = 0
        c.array("lots_out")[0] = 3027 * ONE
        self.assertEqual(c.call("submit_order"), 8)
        self.assertEqual(c.saved["currentMoney"], ONE)
        self.assertEqual(c.arrays["cwic_stock_lots"][0], 0)

    def test_ai_prices_the_first_affordable_listed_slot_once_even_on_refusal(self):
        for cap, result in ((500, 1), ("0.00001", 7)):
            c = Country(MARKET)
            c.ai = True
            c.saved["grossdomesticproduct"] = fp.raw(cap)
            n = len(c.array("listed_slots"))
            first = (c.value("THIS.id") + c.value("global.cwic_stock_day")) // ONE % n
            slot = c.array("listed_slots")[(first + 1) % n] // ONE
            c.array("quote")[c.array("listed_slots")[first] // ONE] = 0
            c.array("quote")[slot] = 100 * ONE
            c.run = Mock(wraps=c.run)
            c.run("cwic_stock_ai_trade")
            self.assertEqual(sum(call.args == ("cwic_stock_price_order",) for call in c.run.call_args_list), 1)
            self.assertEqual(c.arrays["cwic_stock_order_result"][slot], result * ONE)
            self.assertEqual(sum(c.arrays["cwic_stock_lots"]), ONE if result == 1 else 0)

    def test_screen_totals_use_unrounded_marks_and_clear_empty_slots(self):
        c = self.c
        c.run("cwic_stock_init_portfolio")
        # Layout and the scrollbar are outside the valuation pass.
        c.effects["cwic_stock_screen_build_rows"] = []
        c.saved.update(cwic_stock_screen_slot=0, cwic_stock_quantity=ONE)
        c.market(k="1.23456")
        c.array("quote")[:3] = list(map(fp.raw, ("11.117", "12.009", "0.001")))
        c.arrays["cwic_stock_lots"][:3] = [3 * ONE, 0, 11 * ONE]
        c.run("cwic_stock_value_portfolio")
        expected = [c.saved[k] for k in ("cwic_stock_value", "cwic_stock_value_usd", "cwic_stock_lots_total")]
        c.saved["cwic_stock_value"] = 0
        c.run("cwic_stock_screen_refresh")
        self.assertEqual([c.saved[k] for k in ("cwic_stock_value", "cwic_stock_value_usd", "cwic_stock_lots_total")], expected)
        self.assertEqual(c.arrays["cwic_stock_positions"], [0, 2 * ONE])
        self.assertEqual(c.arrays["cwic_stock_position_values"][1], 0)
        self.assertNotEqual(sum(c.arrays["cwic_stock_position_values"]) * 1000, expected[0])

    def test_chain_prices_both_sides_with_one_distribution_per_strike(self):
        c = self.c
        c.run("cwic_stock_fill_tables")
        tables = er.build_option_tables()
        c.saved.update(cwic_stock_screen_slot=0, cwic_opt_screen_tenor=12 * ONE)
        c.array("quote")[0] = fp.raw("105.123")
        c.array("seg_sigma")[0] = fp.raw("0.03751")
        c.run = Mock(wraps=c.run)
        c.run("cwic_stock_screen_refresh_options")
        self.assertEqual(sum(call.args == ("cwic_opt_lookup_ncdf",) for call in c.run.call_args_list), 10)
        self.assertEqual(len(c.arrays["cwic_opt_chain_strikes"]), 5)
        for side, key in ((1, "calls"), (-1, "puts")):
            self.assertEqual(c.arrays["cwic_opt_chain_" + key], [
                er.price_option(c.array("quote")[0], k, side, er.opt_remaining_days(232, 220, 0),
                                c.array("seg_sigma")[0], tables)
                for k in c.arrays["cwic_opt_chain_strikes"]])

    def test_single_contract_does_not_reuse_previous_strike_inputs(self):
        c = self.c
        c.run("cwic_stock_fill_tables")
        tables = er.build_option_tables()
        c.market(weekday=4)
        for days in (20, 0):
            for spot, strike in ((100, 99), (10, 100), (1000, 100), (0, 1), (1, 0), (99, 100)):
                c.array("quote")[0] = spot * ONE
                for side in (-1, 1):
                    c.temp.update(cwic_stock_asset=0, cwic_opt_expiry_in=(220 + days // 5) * ONE,
                                  cwic_opt_strike_in=strike * ONE, cwic_opt_type_in=side * ONE)
                    c.run("cwic_opt_price_contract")
                    self.assertEqual(c.value("cwic_opt_price"), er.price_option(
                        spot * ONE, strike * ONE, side, days, c.array("seg_sigma")[0], tables))

    def test_options_only_and_combined_portfolio_marks_without_cache_writes(self):
        c = self.c
        c.run("cwic_stock_fill_tables")
        book = er.Portfolio(100 * ONE, 7)
        positions = {
            "asset": [0, 2], "type": [1, -1], "strike": [100, 52], "expiry": [224, 232],
            "contracts": [2, 3], "cost": [5, 7], "mark": [901, 902],
        }
        for key, values in positions.items():
            c.arrays["cwic_opt_" + key] = [v * ONE for v in values]
        c.saved.update(cwic_opt_cost_total=12 * ONE, cwic_opt_value=999 * ONE,
                       cwic_opt_realised=2 * ONE, cwic_opt_fees_paid=ONE)
        c.array("seg_sigma")[0] = fp.raw("0.03")
        book.options = [er.OptionPosition(0, 1, 100 * ONE, 224, 2, 5 * ONE),
                        er.OptionPosition(2, -1, 52 * ONE, 232, 3, 7 * ONE)]
        marks = book.value_options(c.array("quote"), c.array("seg_sigma"), 20 * ONE, 220, 0, er.build_option_tables())
        self.assertTrue(c.check("has_portfolio"))
        self.assertTrue(c.check("has_options"))
        for shares in (0, 10):
            if shares:
                c.call("submit_order", asset=IBM, lots=shares)
            before = snapshot(c)
            c.call("read_portfolio")
            self.assertEqual(snapshot(c), before)
            self.assertEqual(c.out("option_contracts"), 5 * ONE)
            self.assertEqual(c.out("option_value"), fp.divide(marks, er.THOUSAND))
            cost = 12 * ONE + c.saved.get("cwic_stock_cost_total", 0)
            value = marks + shares * 10 * ONE
            self.assertEqual(c.out("total_value"), fp.divide(value, er.THOUSAND))
            self.assertEqual(c.out("unrealised"), fp.divide(value - cost, er.THOUSAND))
            self.assertEqual(c.out("realised"), fp.raw("0.002"))
            self.assertEqual(c.out("gdp_room"), fp.divide(50000 * ONE - cost, er.THOUSAND))
            self.assertEqual(c.out("fees"), fp.raw("0.002" if shares else "0.001"))
        c.run("cwic_opt_value_portfolio")
        c.run("cwic_stock_value_portfolio")
        self.assertEqual(c.saved["cwic_opt_value"], marks)
        self.assertEqual(c.saved["cwic_stock_value"], 100 * ONE)
        self.assertNotEqual(c.arrays["cwic_opt_mark"], [901 * ONE, 902 * ONE])

    def test_weekend_settlement_and_separate_manual_receipt(self):
        c = self.c
        c.market(weekday=6)
        self.assertEqual(c.call("preview_order", asset=IBM, lots=10), 19)
        self.assertEqual((c.out("will_queue"), c.out("pending"), c.out("quote_result")), (ONE, 0, ONE))
        self.assertEqual(c.call("submit_order"), 19)
        self.assertEqual((c.out("pending"), c.out("executed"), c.out("cash_change")), (ONE, 0, 0))
        self.assertEqual(c.call("submit_order", lots=3), 17)
        self.assertFalse(c.check("can_submit_order"))
        self.assertTrue(c.check("has_pending_order"))
        c.call("read_position")
        self.assertEqual(c.out("pending_lots"), 10 * ONE)
        # Discard temporaries as at load. Run the normal catalogue sync and settlement.
        c.temp.clear()
        c.run("cwic_stock_sync_catalog")
        c.market(weekday=0)
        c.array("quote")[2] = 60 * ONE
        c.run("cwic_stock_settle_weekend_orders")
        self.assertEqual(c.call("read_order", asset=IBM), 1)
        self.assertEqual((c.out("order_price"), c.out("order_lots")), (60 * ONE, 10 * ONE))
        self.assertEqual(c.out("cash_change"), fp.raw("-0.122"))
        self.assertFalse(c.check("has_pending_order"))
        c.temp.update(cwic_stock_asset=2 * ONE, cwic_stock_order=-ONE)
        c.run("cwic_stock_submit_order")
        self.assertEqual(c.arrays["cwic_stock_order_result"][2], 6 * ONE)
        self.assertEqual(c.call("read_order"), 1)
        self.assertEqual(c.out("order_lots"), 10 * ONE)

    def test_withdrawn_or_denied_weekend_orders_never_show_a_prior_fill(self):
        for code in (2, 3, 4, 10, 18):
            c = Country(MARKET)
            self.assertEqual(c.call("submit_order", asset=NYSE, lots=1), 1)
            c.market(weekday=5)
            self.assertEqual(c.call("submit_order"), 19)
            if code == 10:
                c.run("cwic_stock_cancel_orders")
            else:
                c.market(weekday=0)
                if code == 2:
                    c.saved["currentMoney"] = 0
                if code == 3:
                    c.flags.add("CWIC_DEFAULTED")
                if code == 4:
                    c.closed.add(c.tags["USA"])
                if code == 18:
                    c.ai, c.rules["CWIC_stock_market"] = True, "NO_AI"
                c.run("cwic_stock_settle_weekend_orders")
            self.assertEqual(c.call("read_order"), code)
            self.assertEqual([c.out(k) for k in ("executed", "pending", "cash_change", "commission", "order_price")],
                             [0] * 5)
            self.assertEqual(c.arrays["cwic_stock_lots"][0], ONE)
            self.assertNotIn("cwic_stock_pending_orders", c.flags)

    def test_upgrade_without_new_arrays_does_not_reset_positions_history_or_manual_orders(self):
        c = self.c
        c.run("cwic_stock_init_portfolio")
        c.arrays["cwic_stock_lots"][0] = 8 * ONE
        c.arrays["cwic_stock_pending"][1] = 3 * ONE
        c.flags.add("cwic_stock_pending_orders")
        c.market(history_count=702)
        original = snapshot(c)
        for suffix in ("next_add", "next_mult"):
            del c.arrays["global.cwic_stock_" + suffix]
        c.run("cwic_stock_sync_catalog")
        self.assertEqual(snapshot(c), original)
        self.assertEqual(c.call("read_order", asset=2), 21)
        c.run("cwic_stock_cancel_orders")
        self.assertEqual(c.call("read_order"), 21)

    def test_interventions_target_active_listings_only_and_validate_before_writes(self):
        c = self.c
        before = snapshot(c)
        for temporary, lasting in [(0, 0), (-1, 0), (0, -1), (10, 0), (0, 20)]:
            self.assertEqual(c.call("shock_global", temporary_change=temporary, lasting_change=lasting), 22)
        self.assertEqual(snapshot(c), before)
        c.saved["THIS.id"] = c.tags["CAN"]
        self.assertFalse(c.check("host_has_listings"))
        self.assertEqual(c.call("shock_host", temporary_change=0.1, lasting_change=0), 23)
        c.saved["THIS.id"] = c.tags["USA"]
        self.assertEqual(c.call("shock_host", temporary_change=-0.1, lasting_change=0.1), 0)
        self.assertEqual(c.out("affected"), 9 * ONE)  # the basket, IBM, General Electric, six more; Ford is not listed yet
        self.assertEqual(c.call("shock_asset", asset=IBM, temporary_change=0.05, lasting_change=-0.1), 0)
        self.assertEqual(c.out("affected"), ONE)
        self.assertEqual(c.call("shock_global", temporary_change=0.02, lasting_change=0), 0)
        self.assertEqual(c.out("affected"), 13 * ONE)
        self.assertEqual(c.array("next_add"), [fp.raw(x) for x in (-0.08, 0.02, -0.03, 0.02, 0.02, 0.02, 0, -0.08, 0)] + [0] * 123 + [fp.raw("-0.08")] * 6)
        self.assertEqual(c.array("next_mult"), [fp.raw(x) for x in (1.1, 1, 0.99, 1, 1, 1, 1, 1.1, 1)] + [ONE] * 123 + [fp.raw("1.1")] * 6)
        for name, values in before[1].items():
            if "next_" not in name:
                self.assertEqual(c.arrays[name], values, name)

    def test_next_week_once_with_decay_and_builtin_shock(self):
        c = self.c
        c.run("cwic_stock_fill_tables")
        c.rules["CWIC_stock_market_paths"] = "HISTORICAL"
        c.global_flags.add("WW3_Started")
        # A flat segment lets us execute the entire weekly script without loading a knot tree.
        for key, value in {"seg_w1": 500, "seg_l0": 100, "seg_l1": 100, "rng_a": 47, "rng_b": 143}.items():
            c.array(key)[0] = value * ONE
        c.call("shock_asset", asset=NYSE, temporary_change=0.1, lasting_change=-0.1)
        c.temp.clear()
        c.run("cwic_stock_sync_catalog")
        c.temp["cwic_stock_asset"] = 0
        c.run("cwic_stock_week_step")
        self.assertEqual(c.array("alt_p")[0], fp.raw("0.72"))
        self.assertEqual(c.array("alt_t")[0], fp.raw("-0.15"))
        self.assertEqual(c.array("target_close")[0], fp.raw("61.2"))
        self.assertEqual((c.array("next_add")[0], c.array("next_mult")[0]), (0, ONE))
        c.market(week=221)
        c.run("cwic_stock_week_step")
        self.assertEqual(c.array("alt_t")[0], fp.raw("-0.144"))
        self.assertEqual(c.array("alt_p")[0], fp.raw("0.72"))
        self.assertEqual(c.call("shock_asset", temporary_change=9, lasting_change=19), 15)
        self.assertEqual(c.call("shock_asset", asset=NYSE), 0)
        self.assertEqual(c.call("shock_asset"), 0)
        c.run("cwic_stock_week_step")
        self.assertEqual((c.array("alt_t")[0], c.array("alt_p")[0]), (9 * ONE, 20 * ONE))

    def test_reference_interventions_do_not_change_random_stream_or_other_hosts(self):
        end = START + timedelta(days=19)
        plain = er.Engine(MARKET, fixed_seed=42)
        control = plain.run(START, end)
        hit = er.Engine(MARKET, fixed_seed=42)
        hit.run_day(START)
        self.assertEqual(hit.queue_shock(fp.raw("-0.2"), fp.raw("0.1"), host="USA"), 9)
        self.assertEqual(hit.queue_shock(0, fp.raw("-0.1"), slot=2), 1)
        self.assertEqual(hit.queue_shock(ONE, 0, slot=6), 0)
        hit.run(START + timedelta(days=1), end)
        self.assertEqual(len(control), len(hit.records))
        for a, b in zip(control, hit.records):
            self.assertEqual((a.rng_a, a.rng_b, a.deviation), (b.rng_a, b.rng_b, b.deviation))
            if a.slot in (1, 3, 4, 5) or a.week == week_of(START):  # Tokyo, London, Bombay and Johannesburg
                self.assertEqual(a, b)
            else:
                self.assertEqual(b.persistent, fp.raw("0.99" if a.slot == 2 else "1.1"))
                self.assertEqual(b.transient, fp.raw("-0.2" if a.week == week_of(START) + 1 else "-0.192"))

    def test_public_definitions_are_unique_across_the_mod(self):
        definitions = []
        for folder in ("scripted_effects", "scripted_triggers"):
            for path in (COMMON / folder).glob("*.txt"):
                data = path.read_bytes()
                if API.encode() in data:
                    # Only top-level names declare commands. Output variables share the API prefix.
                    for key, _, value in parse(data.decode("utf-8-sig")):
                        if key and key.startswith(API):
                            self.assertIsInstance(value, list, f"{path.name}: {key}")
                            definitions.append(key)
        public = {key for key in (*EFFECTS, *TRIGGERS) if key.startswith(API)}
        self.assertCountEqual(definitions, public)

    def test_public_contract_tooltips_and_documented_names(self):
        guide = (HERE / "CONTENT_API.md").read_text(encoding="utf8")
        public = {k for k in (*EFFECTS, *TRIGGERS) if k.startswith(API)}
        documented = set(re.findall(r"^\| `(cwic_stock_api_\w+)`", guide, re.MULTILINE))
        documented.update(re.findall(r"\b(cwic_stock_api_\w+)\s*=\s*yes", guide))
        self.assertEqual(public, documented)
        for k in re.findall(r"constant:cwic_stock_\w+\.\w+", guide):
            self.assertIn(k, CONSTANTS)
        text = (COMMON / "scripted_effects/CWIC_Stock_Market_API.txt").read_text(encoding="utf8")
        loc = (COMMON.parent / "localisation/english/CWIC_Stock_Market_l_english.yml").read_text(encoding="utf-8-sig")
        for key in set(re.findall(r"custom_effect_tooltip = (\w+)", text)):
            self.assertEqual(loc.count("\n " + key + ":0"), 1, key)
        for code in re.findall(r"cwic_stock_api_result = (\d+)", text):
            self.assertIn(int(code) * ONE, [v for k, v in CONSTANTS.items() if "stock_result." in k])

    def test_all_cookbook_examples_execute_and_take_the_intended_branches(self):
        guide = (HERE / "CONTENT_API.md").read_text(encoding="utf8")
        examples = [parse(s) for s in re.findall(r"~~~hoi4\n(.*?)~~~", guide, re.DOTALL)]
        trigger, = re.findall(r"~~~hoi4-trigger\n(.*?)~~~", guide, re.DOTALL)
        self.assertEqual(len(examples), 14)
        c = self.c
        c.execute(examples[0])
        self.assertEqual(c.arrays["cwic_stock_lots"][2], 2 * ONE)
        self.assertFalse(c.limit(parse(trigger)))
        c.execute(examples[1])
        self.assertEqual(c.arrays["cwic_stock_lots"][3], 5 * ONE)
        c.execute(examples[2])
        self.assertTrue(c.limit(parse(trigger)))
        self.assertIn("example_stake_acquired", c.flags)
        c.execute(examples[3])
        self.assertEqual(c.arrays["cwic_stock_lots"][2], 7 * ONE)
        for i, count in [(4, 1), (5, 1), (6, 13)]:
            c.execute(examples[i])
            self.assertEqual(c.out("affected"), count * ONE)
        self.assertEqual(c.array("next_add")[1], fp.raw("-0.17"))
        c.array("quote")[0] = 80 * ONE
        c.saved["cwic_stock_cost_total"] = 45000 * ONE
        c.market(history_count=2)
        c.arrays["global.cwic_stock_archive_date_0"] = [ONE, 8 * ONE]
        c.arrays["global.cwic_stock_archive_close_3_0"] = [100 * ONE, 95 * ONE]
        c.arrays["global.cwic_stock_archive_return_3_0"] = [0, -5 * ONE]
        for i, flag in enumerate(("confidence_crisis", "review_investments", "portfolio_losses", "falling_market"), 7):
            c.temp.clear()
            c.execute(examples[i])
            self.assertIn("example_" + flag, c.flags)
        c.market(weekday=6)
        c.execute(examples[11])
        c.temp.clear()
        c.execute(examples[12])
        self.assertIn("example_waiting_bombay", c.flags)
        self.assertNotIn("example_bombay_filled", c.flags)
        c.market(weekday=0)
        c.run("cwic_stock_settle_weekend_orders")
        c.temp.clear()
        c.execute(examples[12])
        self.assertNotIn("example_waiting_bombay", c.flags)
        self.assertIn("example_bombay_filled", c.flags)
        c.economy = False
        c.execute(examples[13])
        self.assertIn("example_non_market_route", c.flags)

    def test_seeded_1949_and_1980_market_days_without_api_calls(self):
        knots = scripts("scripted_effects", "Knots")
        for start in (START, date(1980, 1, 1)):
            sim = Country(MARKET, start)
            sim.effects.update(knots)
            sim.global_flags.add("cwic_stock_ai_paused")
            sim.market(fixed_seed=12345)
            sim.array("quote")[:] = [0] * len(sim.array("quote"))
            ref = er.Engine(MARKET, fixed_seed=12345, with_issuers=True)
            for day in er.game_days(start, start + timedelta(days=15)):
                sim.market(day=game_day(day), weekday=day.weekday())
                sim.run("cwic_stock_run_day")
                ref.run_day(day)
                self.assertEqual(sim.array("quote"), [a.quote for a in ref.assets], day)
                self.assertEqual(sim.array("rng_a"), [a.rng_a for a in ref.assets], day)
                self.assertEqual(sim.array("rng_d"), [a.rng_d for a in ref.assets], day)
                self.assertEqual(sim.saved["global.cwic_stock_k"], ref.k, day)

    def test_native_checker_requires_all_samples_and_validates_disabled_routing(self):
        files = fixture.render(MARKET)
        source = next(content for name, content in files.items() if "scripted_effects" in name)
        samples = [(k, v) for k, v in fixture_content.expected(MARKET)]
        self.assertEqual(re.findall(r"CWIC_FX;api;(\w+);", source), [k for k, _ in samples])
        self.assertIn('log = "CWIC_FX;begin;I"', source)
        self.assertIn("cwic_stock_api_shock_asset = yes", source)
        # Execute generated part I against the shipped effects, including actual knots,
        # weekly pricing, the normal weekend queue and the archive writer/reader.
        sim = Country(MARKET)
        sim.effects.update(scripts("scripted_effects", "Knots"))
        sim.effects.update({k: v for k, _, v in parse(source) if k != "cwic_fx_run"})
        sim.global_flags.add("cwic_stock_ai_paused")
        sim.run("cwic_stock_init_portfolio")
        part = source.split('log = "CWIC_FX;begin;I"')[1].split('log = "CWIC_FX;end;I"')[0]
        sim.execute(parse(part))
        log = [line.split(";") for line in sim.logs if line.startswith("CWIC_FX;api;")]
        for lines, passes in ((log, True), (log[:-1], False), (log + log, False)):
            report = fixture.Report()
            fixture_content.check(MARKET, lines, report)
            self.assertEqual(all(row[1] for row in report.rows), passes, report.rows)
        c = self.c
        c.economy = False
        c.execute(parse("\n".join(fixture_content.disabled_case())))
        self.assertEqual([line.split(";")[2] for line in c.logs if ";api;" in line],
                         ["disabled_order", "disabled_shock"])
        for line in c.logs:
            if ";api;" in line:
                self.assertEqual(fp.raw(line.split(";")[3]), 13 * ONE)

    def test_native_reload_recipe_and_checker_reject_missing_or_double_settlement(self):
        files = fixture_content.reload_files(fixture.DESCRIPTOR)
        script = next(content for name, content in files.items() if "scripted_effects" in name)
        effect = get(parse(script), "cwic_fx_reload_day")
        c = self.c
        c.market(weekday=5)
        c.execute(effect)
        self.assertIn("CWIC_API_RELOAD;queued", c.logs[0])
        c.logs.clear()
        c.temp.clear()
        c.run("cwic_stock_sync_catalog")
        c.market(weekday=6)
        c.execute(effect)
        for week in (221, 222):
            c.temp.clear()
            c.market(week=week, weekday=0)
            c.temp["cwic_stock_asset"] = 2 * ONE
            c.run("cwic_stock_fade_transient")
            c.run("cwic_stock_content_apply_shocks")
            if week == 221:
                c.run("cwic_stock_settle_weekend_orders")
            c.execute(effect)
        for rows, passes in [(c.logs, True), (c.logs[1:], False), (c.logs + c.logs[-1:], False)]:
            path, report = Mock(), fixture.Report()
            path.read_text.return_value = "\n".join(rows)
            fixture_content.check_reload(path, report, fp.raw("0.96"))
            self.assertEqual(all(row[1] for row in report.rows), passes, report.rows)

    def test_a_not_with_several_conditions_reads_as_neither(self):
        # As the game does (seen in game 2026-12-16): NOT = { a b } holds only when neither a nor b holds.
        c = self.c
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):
            c.temp.update(a=a * ONE, b=b * ONE)
            block = parse("NOT = { check_variable = { a = 1 } check_variable = { b = 1 } }")
            self.assertEqual(c.limit(block), not (a or b), (a, b))
            one = parse("NOT = { check_variable = { a = 1 } }")
            self.assertEqual(c.limit(one), not a, (a, b))
            both = parse("OR = { NOT = { check_variable = { a = 1 } } NOT = { check_variable = { b = 1 } } }")
            self.assertEqual(c.limit(both), not (a and b), (a, b))


if __name__ == "__main__":
    unittest.main()
