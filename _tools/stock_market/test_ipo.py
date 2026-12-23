"""Exercise the actual VC and market effects together with fixed-point arithmetic."""
import unittest
from datetime import date, timedelta

import engine_reference as er
import fixture
import fixture_ipo
from content_harness import COMMON, ONE, Country, parse, scripts
from history_path import game_day
from issuers import issuers
from market_data import MarketData

MARKET = MarketData()
ROWS = {x["deal"]: x for x in issuers()}
APPLE = ROWS[23]["slot"]
FX = COMMON / "scripted_effects"


def market(day=date(1980, 12, 11)):
    c = Country(MARKET, day)
    for module in ("IPO", "Screen", "Stories"):
        path = FX / ("CWIC_Venture_Capital_" + module + ".txt")
        c.effects.update({k: v for k, _, v in parse(path.read_text(encoding="utf-8-sig"))})
    c.market(fixed_seed=931)
    c.array("level")[:] = c.array("quote")
    c.run("cwic_stock_activate_core")
    c.run("cwic_stock_activate_listings")
    return c


def offer(c, deal=23, outcome=2):
    c.temp["cwic_vc_a_id"] = deal * ONE
    c.run("cwic_vc_note_backing")
    c.arrays.update({"global.cwic_vc_reg_uid": [deal * ONE], "cwic_vc_pos_uid": [deal * ONE],
                     "cwic_vc_pos_pending": [outcome * ONE], "cwic_vc_pos_offer": [99 * ONE],
                     "cwic_vc_pos_hub": [0], "global.cwic_vc_hub_ipos": [0] * 15})
    c.temp.update(cwic_vc_ridx=0, cwic_vc_p_hub=0, cwic_vc_ipo_p=100 * ONE, cwic_vc_out=outcome * ONE, cwic_vc_pi=0)
    c.run("cwic_vc_ipo_price")
    if outcome != 2 or c.temp["cwic_ip_can"]:
        c.run("cwic_vc_ipo_outcome")


class IPO(unittest.TestCase):
    def test_native_fixture_exercises_actual_offer_and_rejects_a_missing_sale(self):
        source = next(v for k, v in fixture.render(MARKET).items() if "scripted_effects" in k)
        c = market()
        c.effects.update(scripts("scripted_effects", "Knots"))
        c.effects.update({k: v for k, _, v in parse(source) if k == "cwic_fx_reset"})
        c.execute(parse("\n".join(fixture_ipo.cases())))
        rows = [line.split(";") for line in c.logs if line.startswith("CWIC_FX;ipo;")]
        for sample, expected in ((rows, True), (rows[:-1], False), (rows + rows, False)):
            report = fixture.Report()
            fixture_ipo.check(MARKET, sample, report)
            self.assertEqual(report.rows[0][1], expected, report.rows)

    def test_catalog(self):
        self.assertEqual(len(ROWS), 123)
        self.assertEqual([ROWS[n]["key"] for n in (52, 249, 64, 250)], ["Baidu", "Tencent", "Ferranti", "Plessey"])
        self.assertEqual(ROWS[249]["first"], "2004-06-16")
        self.assertIsNone(ROWS[52]["first"])
        self.assertEqual(ROWS[69]["route"], "project")
        self.assertFalse({10, 78, 83, 101, 124} & ROWS.keys())
        self.assertEqual(len({x["slot"] for x in ROWS.values()}), len(ROWS))

    def test_calendar_blocks_and_retries_once_without_late_start_spam(self):
        c = market()
        self.assertEqual(c.value("global.cwic_ipo_tape^num"), 0)
        self.assertEqual(c.call("read_issuer", asset=APPLE+1), 0)
        self.assertEqual((c.out("listed"), c.out("deal"), c.out("listing_day")), (0, 23 * ONE, 0))
        c.closed.add(c.tags["USA"])
        c.market(day=game_day(date(1980, 12, 12)), weekday=4)
        c.run("cwic_stock_activate_listings")
        self.assertEqual(c.value(f"global.cwic_ipo_state^{APPLE}"), 6 * ONE)
        self.assertEqual(c.array("quote")[APPLE], 0)
        c.closed.clear()
        c.market(weekday=6)
        c.run("cwic_stock_activate_listings")
        self.assertEqual(c.array("quote")[APPLE], 0)
        c.market(weekday=0, day=game_day(date(1980, 12, 15)))
        for _ in range(2):
            c.run("cwic_stock_activate_listings")
        self.assertEqual(c.arrays["global.cwic_ipo_tape"], [APPLE * ONE])
        self.assertEqual(c.call("read_issuer", asset=APPLE+1), 0)
        self.assertEqual((c.out("listed"), c.out("origin"), c.out("listing_day")),
                         (ONE, ONE, game_day(date(1980, 12, 15)) * ONE))
        self.assertEqual(c.call("read_issuer", asset=3), 15)

    def test_sponsor_can_intervene_while_offshore_listing_waits(self):
        c = market(date(2004, 6, 15))
        c.closed.add(c.tags["JAP"])
        c.market(day=game_day(date(2004, 6, 16)), weekday=2)
        c.run("cwic_stock_activate_listings")
        slot = ROWS[249]["slot"]
        self.assertEqual(c.value(f"global.cwic_ipo_state^{slot}"), 6 * ONE)
        offer(c, 249, outcome=3)
        c.closed.clear()
        c.run("cwic_stock_activate_listings")
        self.assertEqual(c.value(f"global.cwic_ipo_state^{slot}"), 4 * ONE)
        self.assertEqual(c.array("quote")[slot], 0)
        self.assertEqual(c.value("global.cwic_ipo_due^num"), 0)

    def test_takeover_failure_and_unsold_offer_override_history(self):
        for out, state in ((3, 4), (1, 5), (2, 2), (0, 1)):
            c = market()
            offer(c, outcome=out)
            c.market(day=game_day(date(1981, 1, 1)))
            c.run("cwic_stock_activate_listings")
            self.assertEqual(c.value(f"global.cwic_ipo_state^{APPLE}"), state * ONE)
            self.assertEqual(c.array("quote")[APPLE], 0)
            self.assertIn("cwic_vc_simulated_23", c.global_flags)

    def test_first_seller_opens_once_normal_buy_sell_and_options(self):
        c = market()
        offer(c)
        c.run("cwic_stock_init_portfolio")
        before = c.saved["currentMoney"]
        c.run("cwic_vc_ipo_commit")
        self.assertEqual(c.array("quote")[APPLE], 100 * ONE)
        self.assertEqual(c.arrays["cwic_stock_lots"][APPLE], 0)
        self.assertEqual(before, c.saved["currentMoney"])
        c.array("quote")[APPLE] = 102 * ONE
        c.arrays["cwic_vc_pos_pending"][0] = 12 * ONE
        c.closed.add(c.tags["USA"])
        c.run("cwic_vc_ipo_commit")
        self.assertEqual(c.temp["cwic_ip_pay"], ONE)
        self.assertEqual(c.array("quote")[APPLE], 102 * ONE)
        self.assertEqual(c.arrays["global.cwic_ipo_tape"], [APPLE * ONE])
        self.assertEqual(c.value("global.cwic_vc_hub_ipos^0"), ONE)
        c.closed.clear()
        self.assertEqual(c.call("submit_order", asset=APPLE+1, lots=2), 1)
        self.assertEqual(c.arrays["cwic_stock_lots"][APPLE], 2 * ONE)
        self.assertEqual(c.call("submit_order", asset=APPLE+1, lots=-2), 6)
        c.run("cwic_stock_fill_tables")
        c.saved.update(cwic_stock_screen_slot=APPLE * ONE, cwic_opt_screen_tenor=12 * ONE)
        c.run("cwic_stock_screen_refresh_options")
        self.assertEqual(c.arrays["cwic_opt_chain_strikes"][2], 102 * ONE)

    def test_weekend_order_sync_and_first_archive_offset(self):
        c = market()
        c.market(history_count=7)
        offer(c)
        c.run("cwic_vc_ipo_commit")
        c.market(weekday=5)
        self.assertEqual(c.call("submit_order", asset=APPLE+1, lots=1), 19)
        c.temp.clear()
        c.run("cwic_stock_sync_catalog")
        self.assertEqual(c.value("global.cwic_ipo_tape^num"), ONE)
        self.assertEqual(c.array("archive_first")[APPLE], 7 * ONE)
        c.market(weekday=0)
        c.run("cwic_stock_settle_weekend_orders")
        self.assertEqual(c.arrays["cwic_stock_lots"][APPLE], ONE)
        c.temp.update(cwic_stock_asset=APPLE * ONE, cwic_stock_requested_week=6 * ONE)
        c.run("cwic_stock_read_asset_at_week")
        self.assertEqual(c.value("cwic_stock_record_close"), 0)
        c.run("cwic_stock_archive_week")
        self.assertEqual(c.arrays[f"global.cwic_stock_archive_close_{APPLE}_0"], [100 * ONE])
        c.temp.update(cwic_stock_asset=APPLE * ONE, cwic_stock_requested_week=7 * ONE)
        c.run("cwic_stock_read_asset_at_week")
        self.assertEqual(c.value("cwic_stock_record_close"), 100 * ONE)

    def test_home_exchange_priority_foreign_host_and_no_repricing_of_a_project(self):
        c = market()
        for x in ROWS.values():
            if x["home"] in ("USA", "ENG", "JAP", "RAJ", "BRA"):
                self.assertEqual(c.array("host")[x["slot"]], c.tags[x["home"]], x["name"])
        self.assertEqual(c.call("read_issuer", asset=ROWS[249]["public_id"]), 0)
        self.assertEqual((c.out("home"), c.out("host")), (c.tags["PRC"], c.tags["JAP"]))
        self.assertEqual(c.call("read_issuer", asset=ROWS[69]["public_id"]), 0)
        quote = c.array("quote")[ROWS[69]["slot"]]
        self.assertGreater(quote, 0)
        offer(c, 69, 3)
        self.assertEqual(c.value("global.cwic_ipo_state^69"), 3 * ONE)
        self.assertEqual(c.array("quote")[ROWS[69]["slot"]], quote)

    def test_close_between_offer_and_sale(self):
        c = market()
        offer(c)
        c.closed.add(c.tags["USA"])
        c.run("cwic_vc_ipo_commit")
        self.assertEqual(c.temp["cwic_ip_pay"], 0)
        self.assertEqual(c.value("cwic_vc_pos_pending^0"), 0)
        self.assertEqual(c.value(f"global.cwic_ipo_state^{APPLE}"), ONE)
        self.assertEqual(c.array("quote")[APPLE], 0)

    def test_venue_signal_and_projects(self):
        c = market()
        c.run("cwic_ipo_windows")
        self.assertEqual(c.value("global.cwic_ipo_signal^0"), 0)
        c.market(history_count=14)
        for base in (0, 1, 3, 4, 5, 6):
            c.arrays[f"global.cwic_stock_archive_close_{base}_0"] = [100 * ONE] * 14
            c.arrays[f"global.cwic_stock_archive_return_{base}_0"] = [0] * 14
        for last, odds, factor in ((150, 130, 115), (50, 70, 85), (100, 100, 100)):
            c.arrays["global.cwic_stock_archive_close_0_0"][-1] = last * ONE
            c.run("cwic_ipo_windows")
            offer(c)
            self.assertEqual(c.value("cwic_vc_ipo_p"), odds * ONE)
            self.assertEqual(c.arrays["global.cwic_vc_reg_ipo_factor"][-1], factor * ONE // 100)
        c.closed.add(c.tags["USA"])
        offer(c)
        self.assertEqual(c.value("cwic_vc_ipo_p"), 0)
        c.closed.clear()
        for deal in (69, 22, 10, 78, 83):
            offer(c, deal)
            self.assertEqual(c.value("cwic_ip_can"), 0, deal)
            self.assertEqual(c.value("cwic_ip_project"), ONE)
        offer(c, 1001)
        self.assertEqual(c.value("cwic_ip_asset"), -ONE)
        self.assertEqual(c.value("cwic_ip_can"), ONE)

    def test_record_navigation_and_filter_expiry(self):
        c = market()
        offer(c)
        c.run("cwic_vc_ipo_commit")
        c.arrays.update(cwic_vc_record_id=[23 * ONE, 101 * ONE])
        c.run("cwic_vc_market_summary")
        self.assertEqual(c.arrays["cwic_ip_record"], [APPLE * ONE, -ONE])
        c.flags.update({"cwic_stock_screen_venture", "cwic_vc_sub_record"})
        c.effects["cwic_stock_screen_build_chart"] = []
        c.temp["i"] = 0
        c.run("cwic_vc_click_exchange")
        self.assertEqual(c.saved["cwic_stock_screen_slot"], APPLE * ONE)
        self.assertIn("cwic_vc_sub_record", c.flags)
        self.assertNotIn("cwic_stock_screen_venture", c.flags)
        c.run("cwic_stock_click_recent")
        self.assertEqual(c.arrays["cwic_stock_filtered"], [APPLE * ONE])
        c.market(week=233)
        c.run("cwic_stock_filter_rows")
        self.assertEqual(c.arrays["cwic_stock_filtered"], [])
        c.run("cwic_stock_click_filter")
        self.assertIn(APPLE * ONE, c.arrays["cwic_stock_filtered"])
        self.assertNotIn(ONE, c.arrays["cwic_stock_filtered"])

    def test_2004_daily_prices_match_including_tencent_and_k(self):
        start = date(2004, 6, 14)
        c = Country(MARKET, start)
        c.effects.update(scripts("scripted_effects", "Knots"))
        c.global_flags.add("cwic_stock_ai_paused")
        c.market(fixed_seed=931)
        c.array("quote")[:] = [0] * len(c.array("quote"))
        ref = er.Engine(MARKET, fixed_seed=931, with_issuers=True)
        for day in er.game_days(start, start + timedelta(days=11)):
            c.market(day=game_day(day), weekday=day.weekday())
            c.run("cwic_stock_run_day")
            ref.run_day(day)
            self.assertEqual(c.saved["global.cwic_stock_k"], ref.k)
            self.assertEqual(c.array("quote"), [a.quote for a in ref.assets], day)
        self.assertNotEqual(c.array("quote")[ROWS[249]["slot"]], 100 * ONE)
        self.assertEqual(c.array("quote")[ROWS[52]["slot"]], 0)
        self.assertNotEqual(c.array("quote")[APPLE], c.array("quote")[ROWS[22]["slot"]])


if __name__ == "__main__":
    unittest.main()
