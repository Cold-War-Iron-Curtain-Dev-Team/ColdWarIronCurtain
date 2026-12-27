"""Tests for links.py: growth factor, contagion betas, the event table."""

import copy
import math
import unittest
from datetime import date, timedelta
from functools import cache

import build_baselines
import build_links
import engine_reference as er
import fixture_links
import links
from fixedpoint import SCALE, raw
from history_path import game_day
from market_data import MarketData

SETTLE = links.DEFAULTS["episodes"]["settle_weeks"]


@cache
def pack():
    return MarketData()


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


class HostWeek(unittest.TestCase):
    """The weekly pass as the game script runs it (section 4 of links.py)."""

    def setUp(self):
        self.host = links.HostLinks()
        self.host.looks = SETTLE - 1  # one look of taking stock is left
        self.day = game_day(date(1989, 1, 2))

    def look(self, week, **conditions):
        return self.host.week(week, self.day + 7 * week, 1, 0, {}, conditions)

    def test_market_year_is_the_calendar_year(self):
        day = date(1949, 1, 1)
        while day.year < 2100:
            self.assertEqual(links.market_year(game_day(day)), day.year, day)
            day += timedelta(days=1)

    def test_a_year_without_a_figure_walks_back_to_zero_and_leaves_no_gap(self):
        state = links.new_growth_state()
        state.update(factor=raw("0.05"), index=5, gaps=[raw(100), raw(200)])
        self.assertIsNone(links.growth_reading(state, 6, raw(300), None))
        self.assertEqual((state["target"], state["weeks_left"], state["gaps"]), (0, 13, [raw(100), raw(200)]))
        factors = walk(state, 13)
        self.assertEqual(factors[-1], 0)
        self.assertTrue(all(a > b for a, b in zip(factors, factors[1:])))

    def test_events_are_numbered_in_table_order(self):
        events = links.compiled_events()
        self.assertEqual([event["number"] for event in events.values()], list(range(1, len(events) + 1)))
        self.assertEqual([key for key, event in events.items() if event["scope"] == "world"], ["first_nuclear_use"])
        self.assertEqual({event["kind"] for event in events.values()}, {"tiers", "edge", "signal", "close"})

    def test_tier_steps_pay_the_difference(self):
        crisis = links.compiled_events()["financial_crisis"]
        self.assertEqual(crisis["ranks"], [2, 3, 4])
        self.assertEqual(crisis["steps"][(0, 4)][0], raw("-0.2"))
        self.assertEqual(crisis["steps"][(2, 3)][0] + crisis["steps"][(3, 4)][0], crisis["steps"][(2, 4)][0])
        self.assertEqual(crisis["steps"][(0, 2)][0] + crisis["steps"][(2, 4)][0], crisis["steps"][(0, 4)][0])

    def test_an_episode_ends_after_the_gap(self):
        self.assertEqual(links.episode(2, 0, 0, 10, 26), (True, 0, 10))
        self.assertEqual(links.episode(2, 2, 10, 11, 26), (False, 2, 11))
        self.assertEqual(links.episode(0, 2, 11, 37, 26), (False, 2, 11))   # 26 weeks away: still the same episode
        self.assertEqual(links.episode(0, 2, 11, 38, 26), (False, 0, 11))   # 27: over
        self.assertEqual(links.episode(3, 2, 11, 12, 26), (True, 2, 12))
        self.assertEqual(links.episode(2, 4, 20, 46, 26), (False, 4, 46))   # back within the gap: already paid
        # Only a look at its absence ends an episode: a jump in the calendar makes no news of a standing crisis.
        self.assertEqual(links.episode(2, 2, 209, 763, 26), (False, 2, 763))

    def test_reach_grades_the_fall_at_its_thresholds(self):
        one = SCALE
        self.assertEqual(links.reach(raw("-0.05"), one), (raw("-0.05"), 1))
        self.assertEqual(links.reach(raw("-0.04999"), one), (raw("-0.04999"), 0))
        self.assertEqual(links.reach(raw("-0.12"), one), (raw("-0.12"), 2))
        self.assertEqual(links.reach(raw("-0.4"), raw("0.25")), (raw("-0.1"), 1))
        self.assertEqual(links.reach(raw("0.3"), one), (raw("0.3"), 0))
        self.assertEqual(links.reach(raw("-0.00001"), raw("0.5")), (0, 0))  # cut to nothing: no line, no shock

    def test_the_first_eight_looks_only_take_stock(self):
        # As a campaign begins: nothing holds at the market's first look, the economy seeds its crisis after it.
        host, day = links.HostLinks(), game_day(date(1949, 5, 23))
        seeded = {"financial_crisis": "MEDIUM", "capital_controls": True, "nuclear_strike": True}
        self.assertEqual(host.week(0, day, 0, 0, {}, {}), [])
        for week in range(1, SETTLE + 2):
            self.assertEqual(host.week(week, day + 7 * week, 0, 0, {}, dict(seeded, nuclear_strike=week < SETTLE)), [])
        strikes = host.week(SETTLE + 2, day + 70, 0, 0, {}, {"financial_crisis": "HIGH", "capital_controls": True})
        self.assertEqual([strike[:2] for strike in strikes], [("financial_crisis", raw("-0.05"))])

    def test_the_last_settling_look_takes_stock(self):
        self.assertEqual(self.look(0, financial_crisis="HIGH", capital_controls=True, leaves_market_economy=True), [])
        self.assertEqual(self.look(1, financial_crisis="HIGH", capital_controls=True, leaves_market_economy=True), [])
        # It began outside the market economy: its exchange was never shut, so nothing reopens.
        self.assertEqual(self.look(2), [])
        self.assertFalse(self.host.closed)

    def test_a_crisis_rising_pays_each_tier_once(self):
        self.look(0)
        self.assertEqual([s[:2] for s in self.look(1, financial_crisis="MEDIUM")], [("financial_crisis", raw("-0.05"))])
        self.assertEqual(self.look(2, financial_crisis="MEDIUM"), [])
        self.assertEqual([s[1] for s in self.look(3, financial_crisis="EXTREME")], [raw("-0.15")])
        self.assertEqual(self.look(4, financial_crisis="HIGH"), [])
        self.assertEqual(self.look(5), [])
        self.assertEqual(self.look(20, financial_crisis="EXTREME"), [])          # the same episode
        for week in range(21, 48):
            self.assertEqual(self.look(week), [])                                 # away for 27 weekly looks
        self.assertEqual([s[1] for s in self.look(48, financial_crisis="MEDIUM")], [raw("-0.05")])  # a new one

    def test_a_standing_crisis_is_no_news_after_a_jump_in_the_calendar(self):
        # The fixture's parts jump years; a campaign does when its market is switched off for a time.
        self.assertEqual(self.look(0, financial_crisis="MEDIUM"), [])
        self.assertEqual(self.look(554, financial_crisis="MEDIUM"), [])
        self.assertEqual([s[1] for s in self.look(555, financial_crisis="HIGH")], [raw("-0.05")])

    def test_a_tier_above_the_table_pays_as_the_highest_listed(self):
        self.look(0)
        strikes = self.look(1, collapse_spiral="EXTREME", capital_flight="LOW")
        self.assertEqual([s[0] for s in strikes], ["collapse_spiral"])
        self.assertEqual(strikes[0][1:4], (raw("-0.15"), raw("-0.1"), raw("-0.235")))

    def test_an_edge_strikes_when_it_begins_and_again_after_it_has_gone(self):
        self.look(0)
        self.assertEqual([s[0] for s in self.look(1, capital_controls=True)], ["capital_controls"])
        self.assertEqual(self.look(2, capital_controls=True), [])
        self.assertEqual(self.look(3), [])
        strike = self.look(4, capital_controls=True)[0]
        self.assertEqual(strike[1:], (raw("-0.05"), 0, raw("-0.05"), False))

    def test_an_exchange_closes_and_reopens_lower(self):
        self.look(0)
        self.assertEqual(self.look(1, leaves_market_economy=True),
                         [("leaves_market_economy", 0, 0, raw("-0.25"), True)])
        self.assertTrue(self.host.closed)
        self.assertEqual(self.look(2, leaves_market_economy=True), [])
        self.assertEqual(self.look(3), [("leaves_market_economy_reopens", 0, raw("-0.5"), 0, False)])
        self.assertFalse(self.host.closed)

    def test_a_signal_strikes_every_week_it_is_raised(self):
        self.look(0)
        self.assertEqual([s[0] for s in self.look(1, nuclear_strike=True)], ["nuclear_strike"])
        self.assertEqual([s[1:4] for s in self.look(2, nuclear_strike=True)], [(raw("-0.2"), raw("-0.25"), raw("-0.4"))])


def quoted(engine):
    """The listings still on their exchange: two shares have left New York by 1989. Gold and the currencies have none."""
    return [asset for asset in engine.assets if asset.quote and asset.host]


class EngineLinks(unittest.TestCase):
    """Engine.hosts_week: the pass inside the weekly step."""

    START = date(1989, 1, 2)

    def engine(self):
        engine = er.Engine(pack(), fixed_seed=41)
        for host in engine.host_order:
            engine.economy[host] = {"year_index": 1, "growth": 0, "conditions": {}}
            engine.links[host].looks = SETTLE - 1  # one look of taking stock is left
        return engine

    def weeks(self, engine, first, last):
        engine.run(self.START + timedelta(weeks=first), self.START + timedelta(weeks=last, days=6))

    def closes(self, engine, week):
        base = er.week_of(self.START)
        return {record.slot: record for record in engine.records if record.week == base + week}

    def test_hosts_are_the_exchange_hosts_in_slot_order(self):
        self.assertEqual(pack().hosts(), ["USA", "JAP", "ENG", "RAJ", "SAF", "BRA"])

    def test_an_idle_economy_changes_no_price(self):
        plain, idle = er.Engine(pack(), fixed_seed=41), self.engine()
        plain.hosts_week = lambda: None
        self.weeks(plain, 0, 9)
        self.weeks(idle, 0, 9)
        self.assertEqual(plain.records, idle.records)
        self.assertEqual({entry[0] for entry in idle.link_log}, {"growth"})  # the baseline roll, noted once a host

    def test_a_strike_moves_the_host_and_reaches_the_others_by_their_beta(self):
        calm, struck = self.engine(), self.engine()
        self.weeks(calm, 0, 2)
        self.weeks(struck, 0, 0)
        struck.economy["USA"]["conditions"]["nuclear_strike"] = True
        self.weeks(struck, 1, 2)
        events = [entry for entry in struck.link_log if entry[0] == "event"]
        self.assertEqual([entry[2:7] for entry in events], [(1, 7, raw("-0.2"), raw("-0.25"), raw("-0.4"))])
        reached = {entry[2]: entry for entry in struck.link_log if entry[0] == "reach"}
        self.assertEqual(sorted(reached), [2, 3, 4, 5, 6])
        for number, entry in reached.items():
            beta = struck.betas[(struck.host_order[number - 1], "USA")]
            self.assertEqual(entry[4:6], links.reach(raw("-0.4"), beta))
        before, after = self.closes(calm, 1), self.closes(struck, 1)
        for asset in quoted(struck):
            self.assertLess(after[asset.slot].close, before[asset.slot].close, asset.host)
            lasting = raw("0.75") if asset.host == "USA" else SCALE
            self.assertEqual(after[asset.slot].persistent, lasting, asset.host)
        self.assertFalse(struck.economy["USA"]["conditions"]["nuclear_strike"])   # the pass takes the signal down
        self.assertEqual(len([entry for entry in struck.link_log if entry[0] == "event"]), 1)

    def test_the_growth_factor_enters_the_close_and_the_record_only_rule_takes_it_out(self):
        record = links.growth_record(pack(), "USA")
        level, moved = self.engine(), self.engine()
        for engine, extra in ((level, 0), (moved, 500)):
            self.weeks(engine, 0, 0)
            engine.economy["USA"].update(year_index=2, growth=record[1988])
            self.weeks(engine, 1, 51)
            engine.economy["USA"].update(year_index=3, growth=record[1989] + raw(extra))
            self.weeks(engine, 52, 66)
        self.assertEqual(moved.links["USA"].growth["factor"], raw("0.1"))     # five points of pace: ten percent
        self.assertEqual(level.links["USA"].growth["factor"], 0)
        a, b = self.closes(level, 66), self.closes(moved, 66)
        for asset in quoted(moved):
            ratio = b[asset.slot].close / a[asset.slot].close
            self.assertAlmostEqual(ratio, 1.1 if asset.host == "USA" else 1.0, places=4, msg=asset.host)
        moved.wiggle = False
        self.weeks(moved, 67, 67)
        self.assertTrue(all(asset.growth == 0 for asset in moved.assets))
        self.assertEqual(moved.links["USA"].growth["factor"], raw("0.1"))     # the host keeps it for the day the rule ends

    def test_world_news_strikes_every_quoted_listing_once(self):
        engine = self.engine()
        self.weeks(engine, 0, 0)
        engine.world["first_nuclear_use"] = True
        self.weeks(engine, 1, 3)
        world = [entry for entry in engine.link_log if entry[0] == "world"]
        self.assertEqual([entry[2:] for entry in world], [(8, raw("-0.15"), 0, len(quoted(engine)))])

    def test_a_world_that_begins_after_first_use_has_no_news(self):
        engine = self.engine()
        engine.world["first_nuclear_use"] = True
        self.weeks(engine, 0, 3)
        self.assertFalse([entry for entry in engine.link_log if entry[0] == "world"])


class GeneratedLinks(unittest.TestCase):
    """build_links.py: the tables the script reads are the twin's."""

    @classmethod
    def setUpClass(cls):
        cls.tables = build_links.render_tables(pack())
        cls.ideas = build_links.render_ideas(pack())

    def test_every_host_event_has_a_check_called_in_table_order(self):
        events = links.compiled_events(links.settings(pack().catalog))
        names = [f"cwic_stock_links_check_{key}" for key, event in events.items() if event["scope"] == "host"]
        body = self.tables.split("cwic_stock_links_check_host = {")[1].split("}")[0]
        self.assertEqual([line.strip().split(" = ")[0] for line in body.strip().splitlines()], names)
        for name in names:
            self.assertEqual(self.tables.count(f"\n{name} = {{"), 1, name)

    def test_spread_table_is_the_compiled_betas(self):
        betas = links.compiled_betas(pack(), pack().hosts(), links.settings(pack().catalog))
        self.assertEqual(self.tables.count("cwic_stock_links_reach = yes"), len(betas))
        for (reached, origin), beta in betas.items():
            number = pack().hosts().index(origin) + 1
            line = next(line for line in self.tables.splitlines()
                        if line.strip().startswith(f"{reached} = {{") and f"cwic_sl_origin = {number} }}" in line)
            self.assertIn(f"cwic_sl_beta = {build_links.literal(beta)} }}", line)

    def test_growth_table_has_a_figure_or_the_marker_for_every_year(self):
        market = pack()
        years = market.catalog["coverage_end"][:4]
        for host in market.hosts():
            block = self.tables.split(f"limit = {{ tag = {host} }}")[1].split("\n\t\t}")[0]
            figures = block.count("add_to_array = { cwic_stock_hist_growth =")
            self.assertEqual(figures, int(years) - links.FIRST_YEAR + 1, host)
        saf = self.tables.split("limit = { tag = SAF }")[1]
        self.assertTrue(saf.strip().startswith("add_to_array = { cwic_stock_hist_growth = 1000000 } add_to_array = "
                                               "{ cwic_stock_hist_growth = 1000000 }"))

    def test_capital_controls_charge_a_holder_from_abroad_on_a_sale_only(self):
        day = game_day(date(1989, 6, 1))
        plain = er.fee_rate(pack(), "london-basket", day, False)
        self.assertEqual(er.fee_rate(pack(), "london-basket", day, False, controlled=True), plain + raw("0.15"))
        self.assertEqual(er.fee_rate(pack(), "london-basket", day, True, controlled=True),
                         er.fee_rate(pack(), "london-basket", day, True))
        tables = build_baselines.render_tables(pack())
        fee = tables.split("cwic_stock_read_fee = {")[1].split("\n}\n")[0]
        self.assertIn("limit = { check_variable = { cwic_stock_order < 0 } cwic_stock_links_controlled_sale = yes }", fee)
        self.assertIn("add_to_temp_variable = { cwic_stock_fee_rate = 0.15 }", fee)
        self.assertTrue(fee.rstrip().endswith("}"))

    def test_ideas_carry_the_design_modifiers(self):
        config = links.settings(pack().catalog)
        for name, key in (("cwic_stock_market_tremor", "tremor_modifiers"), ("cwic_stock_financial_panic", "panic_modifiers")):
            block = self.ideas.split(f"{name} = {{")[1]
            for modifier, value in config["contagion"][key].items():
                self.assertIn(f"{modifier} = {value}", block.split("modifier = {")[1].split("}")[0])

    def test_script_text_is_balanced_ascii_with_lower_case_loops(self):
        import fixture
        script = "\n".join(fixture_links.cases(fixture.year_loops, pack()))
        for text in (self.tables, self.ideas, script):
            self.assertEqual(text.count("{"), text.count("}"))
            self.assertTrue(text.isascii())
            self.assertNotIn("$", text)
        self.assertNotRegex(script, r"value = [a-z_]*[A-Z]")


class FixtureSchedule(unittest.TestCase):
    def test_the_schedule_exercises_every_event_and_every_kind_of_line(self):
        main, early = fixture_links.expected(pack())
        self.assertEqual({entry[0] for entry in main.link_log}, set(fixture_links.WHOLE))
        numbers = {entry[3] for entry in main.link_log if entry[0] == "event"}
        events = links.compiled_events(links.settings(pack().catalog))
        hosts = {event["number"] for event in events.values() if event["scope"] == "host"}
        self.assertEqual(numbers, hosts | {106})
        self.assertTrue(any(entry[5] == 1 for entry in main.link_log if entry[0] == "reach"))
        self.assertTrue(any(entry[5] == 2 for entry in main.link_log if entry[0] == "reach"))
        targets = {entry[5] for entry in main.link_log if entry[0] == "growth"}
        self.assertIn(raw("0.2"), targets)
        self.assertIn(raw("-0.2"), targets)
        saf = [entry for entry in early.link_log if entry[0] == "growth" and entry[2] == 5]
        self.assertEqual((saf[0][6], saf[-1][4], saf[-1][6]), (12, 0, 0))


if __name__ == "__main__":
    unittest.main()
