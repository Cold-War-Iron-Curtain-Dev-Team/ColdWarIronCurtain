"""Tests for links.py: growth factor, contagion betas, the event table."""

import copy
import math
import unittest

import links
from fixedpoint import raw
from market_data import MarketData


def reading(state, index, campaign, historical, config=None):
    return links.growth_reading(state, index, raw(campaign), raw(historical), config)


def walk(state, weeks):
    return [links.growth_week(state) for _ in range(weeks)]


class GrowthFactor(unittest.TestCase):
    def test_a_campaign_on_the_record_never_moves(self):
        path = links.growth_path([(0, 0)] + [(g, g) for g in (410, -120, 655, 230, 0, 875, -310, 95)])
        self.assertEqual(set(path), {0.0})

    def test_baseline_roll_and_first_full_year_set_no_target(self):
        state = links.new_growth_state()
        self.assertIsNone(reading(state, 1, 0, 300))          # the economy's baseline roll
        self.assertEqual(reading(state, 2, 900, 300), 0)      # first full year: the level later years are measured from
        self.assertEqual(state["target"], 0)
        self.assertEqual(set(walk(state, 13)), {0})

    def test_a_standing_bias_leaves_prices_alone(self):
        # The economy model runs two points hot every year: no change of pace, no move.
        path = links.growth_path([(0, 0)] + [(g + 200, g) for g in (410, 380, 290, 510, 450, 300, 220)])
        self.assertEqual(set(path), {0.0})

    def test_one_point_of_pace_is_two_percent_after_thirteen_weeks(self):
        state = links.new_growth_state()
        reading(state, 1, 0, 0)
        reading(state, 2, 300, 300)
        walk(state, 52)
        self.assertEqual(reading(state, 3, 400, 300), raw(100))
        self.assertEqual(state["target"], raw("0.02"))
        steps = walk(state, 13)
        self.assertEqual(steps[-1], raw("0.02"))
        self.assertEqual(steps, sorted(steps))
        self.assertEqual(steps[0], raw("0.02") // 13)         # truncated step, as the game divides
        self.assertEqual(walk(state, 5), [raw("0.02")] * 5)  # then it stays

    def test_the_walk_lands_exactly_although_steps_truncate(self):
        state = links.new_growth_state()
        reading(state, 1, 0, 0)
        reading(state, 2, 0, 0)
        reading(state, 3, 333, 0)                             # pace 333: target 0.0666, not a multiple of 13 counts
        self.assertEqual(state["target"], 6660)
        self.assertNotEqual(state["step"] * 13, state["target"])
        self.assertEqual(walk(state, 13)[-1], 6660)

    def test_cap_both_ways(self):
        for campaign, expected in ((2500, raw("0.2")), (-2500, raw("-0.2"))):
            state = links.new_growth_state()
            reading(state, 1, 0, 0)
            reading(state, 2, 0, 0)
            reading(state, 3, campaign, 0)
            self.assertEqual(state["target"], expected)

    def test_a_lasting_boom_fades_from_the_price(self):
        # Three points above the record every year from the fourth year on: the factor returns to zero
        # once five such years fill the memory (the accepted limit: pace, not level).
        readings = [(0, 0), (300, 300), (300, 300), (300, 300)] + [(600, 300)] * 8
        path = links.growth_path(readings)

        def year(number):
            return path[(number - 1) * 52 + 51]    # the factor at the end of that reading's year

        self.assertAlmostEqual(year(5), 0.06)                 # first boom year: pace 300
        self.assertGreater(year(5), year(6))
        self.assertGreater(year(6), year(7))
        self.assertEqual(year(10), 0.0)                       # five boom years in memory
        self.assertEqual(year(12), 0.0)

    def test_memory_keeps_five_readings(self):
        state = links.new_growth_state()
        for index, gap in enumerate((0, 100, 200, 300, 400, 500, 600), 1):
            reading(state, index, gap, 0)
        self.assertEqual(state["gaps"], [raw(g) for g in (200, 300, 400, 500, 600)])

    def test_a_reading_is_taken_once(self):
        state = links.new_growth_state()
        reading(state, 1, 0, 0)
        reading(state, 2, 100, 0)
        reading(state, 3, 300, 0)
        before = copy.deepcopy(state)
        self.assertIsNone(reading(state, 3, 900, 0))          # the same yearly roll seen again next week
        self.assertEqual(state, before)

    def test_a_new_reading_mid_walk_starts_from_where_the_factor_stands(self):
        state = links.new_growth_state()
        reading(state, 1, 0, 0)
        reading(state, 2, 0, 0)
        reading(state, 3, 500, 0)                             # target 0.10
        walk(state, 6)
        standing = state["factor"]
        self.assertTrue(0 < standing < raw("0.1"))
        reading(state, 4, 0, 0)                               # pace 0 - mean(0, 500) = -250: target -0.05
        self.assertEqual(state["target"], raw("-0.05"))
        steps = walk(state, 13)
        self.assertLess(steps[0], standing)
        self.assertEqual(steps[-1], raw("-0.05"))

    def test_settings_come_from_the_catalogue(self):
        config = links.settings({"engine": {"links": {"growth": {"gain": 1, "walk_weeks": 4}}}})
        state = links.new_growth_state()
        reading(state, 1, 0, 0, config)
        reading(state, 2, 0, 0, config)
        reading(state, 3, 100, 0, config)
        self.assertEqual(state["target"], raw("0.01"))
        self.assertEqual(walk(state, 4)[-1], raw("0.01"))
        self.assertEqual(links.DEFAULTS["growth"]["gain"], 2)  # the defaults are not edited in place


class Betas(unittest.TestCase):
    def test_slope_is_recovered_and_kept_between_zero_and_one(self):
        months = [(1950 + n // 12, n % 12 + 1) for n in range(120)]
        a = {month: math.sin(n * 1.7) * 0.05 for n, month in enumerate(months)}
        noise = {month: math.cos(n * 2.3) * 0.0001 for n, month in enumerate(months)}
        half = {month: 0.5 * a[month] + noise[month] for month in months}
        double = {month: 2.0 * a[month] for month in months}
        against = {month: -0.7 * a[month] for month in months}
        value, slope, count = links.beta(half, a)
        self.assertAlmostEqual(value, 0.5, places=2)
        self.assertAlmostEqual(slope, 0.5, places=2)
        self.assertEqual(count, 120)
        self.assertEqual(links.beta(double, a)[0], 1.0)
        self.assertAlmostEqual(links.beta(double, a)[1], 2.0)
        self.assertEqual(links.beta(against, a)[0], 0.0)

    def test_too_few_common_months_is_no_link(self):
        a = {(1960, m): 0.01 * m for m in range(1, 13)}
        b = {(1960, m): 0.02 * m for m in range(1, 13)}
        self.assertEqual(links.beta(b, a), (0.0, None, 12))
        self.assertEqual(links.beta(b, a, minimum_months=12)[0], 1.0)

    def test_the_pack_gives_a_full_table_of_sane_links(self):
        market = MarketData()
        baskets = links.host_baskets(market)
        self.assertEqual(baskets["USA"], "nyse-basket")       # the basket stands for the host, not IBM
        self.assertEqual(set(baskets), {"USA", "JAP", "ENG", "RAJ", "SAF", "BRA"})
        table = links.beta_table(market)
        self.assertEqual(len(table), 30)
        for (reached, origin), (value, slope, count) in table.items():
            self.assertTrue(0.0 <= value <= 1.0, (reached, origin))
            if slope is None:
                self.assertEqual(value, 0.0)
            else:
                self.assertGreaterEqual(count, 36)
        # London has shared New York's monthly moves through the sourced years.
        self.assertGreater(table[("ENG", "USA")][0], 0.2)

    def test_monthly_changes_skip_yearly_stretches_and_series_changes(self):
        market = MarketData()
        changes = links.monthly_changes(market, "nyse-basket")
        self.assertGreater(len(changes), 300)
        self.assertTrue(all(abs(value) < 0.5 for value in changes.values()))
        # Sao Paulo is listed from 1968: no change before its first published month.
        self.assertGreaterEqual(min(links.monthly_changes(market, "sao-paulo-basket")), (1968, 1))


class Events(unittest.TestCase):
    def setUp(self):
        self.config = links.settings()
        self.events = self.config["events"]

    def test_defaults_are_valid_and_inside_the_shock_calls_limits(self):
        links.validate(links.DEFAULTS)
        for event in self.events.values():
            for move in list(event.get("tiers", {}).values()) or [event]:
                temporary, lasting = links.api_arguments(move)
                self.assertTrue(-0.9 <= temporary <= 9)
                self.assertTrue(-0.95 <= lasting <= 19)

    def test_api_arguments(self):
        self.assertEqual(links.api_arguments({"persistent": 0.75, "transient": -0.2}), (-0.2, -0.25))
        self.assertEqual(links.api_arguments({"transient": -0.05}), (-0.05, 0.0))

    def test_size_combines_both_parts(self):
        self.assertAlmostEqual(links.size_of({"persistent": 0.9, "transient": -0.15}), -0.235)
        self.assertAlmostEqual(links.size_of({"transient": -0.05}), -0.05)

    def test_tiers_pay_the_difference_once(self):
        crisis = self.events["financial_crisis"]
        self.assertIsNone(links.tier_move(crisis, "LOW"))
        self.assertEqual(links.tier_move(crisis, "MEDIUM"), {"persistent": 1.0, "transient": -0.05})
        self.assertIsNone(links.tier_move(crisis, "MEDIUM", paid="MEDIUM"))
        step = links.tier_move(crisis, "HIGH", paid="MEDIUM")
        self.assertAlmostEqual(step["transient"], -0.05)
        step = links.tier_move(crisis, "EXTREME", paid="HIGH")
        self.assertAlmostEqual(step["transient"], -0.10)
        self.assertEqual(links.tier_move(crisis, "EXTREME"), {"persistent": 1.0, "transient": -0.20})  # straight to the top
        self.assertIsNone(links.tier_move(crisis, "MEDIUM", paid="EXTREME"))  # easing pays nothing back
        total = sum(links.tier_move(crisis, tier, paid)["transient"]
                    for tier, paid in (("MEDIUM", None), ("HIGH", "MEDIUM"), ("EXTREME", "HIGH")))
        self.assertAlmostEqual(total, -0.20)

    def test_a_tier_missing_from_the_table_waits_for_the_next(self):
        spiral = self.events["collapse_spiral"]
        self.assertIsNone(links.tier_move(spiral, "MEDIUM"))
        self.assertEqual(links.tier_move(spiral, "HIGH"), {"persistent": 0.9, "transient": -0.15})
        self.assertIsNone(links.tier_move(spiral, "EXTREME", paid="HIGH"))  # nothing listed above high

    def test_spread_scales_by_beta_and_grades_the_penalty(self):
        betas = {("ENG", "USA"): (0.6, 0.6, 400), ("JAP", "USA"): (0.3, 0.3, 300), ("RAJ", "USA"): (0.0, -0.1, 300),
                 ("USA", "ENG"): (0.4, 0.4, 400)}
        crisis = self.events["financial_crisis"]
        move = links.tier_move(crisis, "EXTREME")
        reached = links.spread(crisis, move, "USA", betas)
        self.assertEqual(set(reached), {"ENG", "JAP"})        # no link to Bombay, never the origin itself
        self.assertAlmostEqual(reached["ENG"]["transient"], -0.12)
        self.assertEqual(reached["ENG"]["idea"], "panic")
        self.assertAlmostEqual(reached["JAP"]["transient"], -0.06)
        self.assertEqual(reached["JAP"]["idea"], "tremor")
        mild = links.spread(crisis, links.tier_move(crisis, "MEDIUM"), "USA", betas)
        self.assertEqual({host: item["idea"] for host, item in mild.items()}, {"ENG": None, "JAP": None})

    def test_what_does_not_spread(self):
        betas = {("ENG", "USA"): (0.6, 0.6, 400)}
        controls = self.events["capital_controls"]
        self.assertEqual(links.spread(controls, controls, "USA", betas), {})
        first_use = self.events["first_nuclear_use"]
        self.assertEqual(links.spread(first_use, first_use, "USA", betas), {})  # it already reaches every asset

    def test_a_rise_spreads_without_a_penalty(self):
        betas = {("ENG", "USA"): (0.6, 0.6, 400)}
        boom = {"scope": "host", "spreads": True, "transient": 0.3}
        self.assertEqual(links.spread(boom, boom, "USA", betas)["ENG"]["idea"], None)

    def test_a_closing_exchange_spreads_its_stated_size(self):
        betas = {("ENG", "USA"): (0.6, 0.6, 400)}
        closing = self.events["leaves_market_economy"]
        reached = links.spread(closing, closing, "USA", betas)
        self.assertAlmostEqual(reached["ENG"]["transient"], -0.15)
        self.assertEqual(reached["ENG"]["idea"], "panic")

    def test_bad_tables_are_refused(self):
        for change in ({"events": {"x": {"scope": "host", "transient": -0.95}}},
                       {"events": {"x": {"scope": "nowhere", "transient": -0.1}}},
                       {"events": {"x": {"scope": "host", "tiers": {"HIGH": {"transient": -0.2}, "EXTREME": {"transient": -0.1}}}}},
                       {"contagion": {"panic_at": -0.01}},
                       {"growth": {"cap": 1.5}}):
            with self.assertRaises(ValueError):
                links.settings({"engine": {"links": change}})

    def test_corporate_timer(self):
        self.assertEqual(links.corporate_timer(1.0, 0.0, 0), 0)
        self.assertEqual(links.corporate_timer(0.85, -0.10, 0), 6)    # 0.765
        self.assertEqual(links.corporate_timer(0.8, 0.0, 2), 6)       # at the floor counts
        self.assertEqual(links.corporate_timer(0.7, 0.0, 9), 9)       # never lowered here
        self.assertEqual(links.corporate_timer(0.9, -0.05, 3), 3)     # 0.855: left to count down


if __name__ == "__main__":
    unittest.main()
