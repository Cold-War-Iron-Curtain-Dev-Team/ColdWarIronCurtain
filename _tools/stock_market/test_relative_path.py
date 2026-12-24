"""Tests of the company-share path: restating, the ratio to the basket, the pinned walk, the pack's shares, the yield path."""

import math
import random
import unittest
from datetime import date
from fractions import Fraction
from functools import cache

import build_baselines
import engine_reference as er
import fixedpoint as fp
import relative_path as rp
from history_path import PATH_START, Knot, block_of, friday, week_of
from market_data import MarketData


def eighths(whole, numerator=0, denominator=8):
    return Fraction(whole) + Fraction(numerator, denominator)


class Restating(unittest.TestCase):
    """Figures as printed in the Bank and Quotation Record, January issues of 1951 to 1957."""

    def test_one_split(self):
        # General Motors: 97 7/8 at the end of 1954, three for one in September 1955, 46 1/4 at the end of 1955.
        closes = [rp.Close(date(1954, 12, 31), eighths(97, 7)), rp.Close(date(1955, 12, 30), eighths(46, 1, 4))]
        after = rp.restated(closes, [rp.Action(date(1955, 9, 26), 3)])
        self.assertEqual([close.value for close in after], [eighths(97, 7) / 3, eighths(46, 1, 4)])

    def test_two_splits_multiply(self):
        # Standard Oil (New Jersey): two for one in June 1951, three for one in January 1956.
        actions = [rp.Action(date(1951, 6, 13), 2), rp.Action(date(1956, 1, 31), 3)]
        closes = [rp.Close(date(1950, 12, 30), eighths(91, 3, 4)), rp.Close(date(1951, 12, 31), eighths(75, 3, 4)),
                  rp.Close(date(1956, 12, 31), eighths(58, 3, 4))]
        after = rp.restated(closes, actions)
        self.assertEqual([close.value for close in after],
                         [eighths(91, 3, 4) / 6, eighths(75, 3, 4) / 3, eighths(58, 3, 4)])

    def test_a_figure_on_the_day_of_the_action_is_per_new_share(self):
        day = date(1955, 9, 26)
        after = rp.restated([rp.Close(day, 40.0)], [rp.Action(day, 3)])
        self.assertEqual(after[0].value, 40.0)

    def test_a_factor_must_be_positive(self):
        with self.assertRaises(ValueError):
            rp.restated([rp.Close(date(1950, 1, 3), 10.0)], [rp.Action(date(1951, 1, 2), 0)])


class Ratio(unittest.TestCase):
    def test_the_level_is_met_exactly_under_a_thousand_points(self):
        generator = random.Random(1949)
        for _ in range(2000):
            basket = generator.randrange(5 * fp.SCALE, 1000 * fp.SCALE)
            level = generator.randrange(fp.SCALE // 10, 900 * fp.SCALE)
            self.assertEqual(rp.level_from(basket, rp.ratio_for(level, basket)), level)

    def test_never_below_and_within_the_bound_above_a_thousand_points(self):
        generator = random.Random(1992)
        for _ in range(2000):
            basket = generator.randrange(1000 * fp.SCALE, 4000 * fp.SCALE)
            level = generator.randrange(fp.SCALE, 900 * fp.SCALE)
            ratio = rp.ratio_for(level, basket)
            excess = rp.level_from(basket, ratio) - level
            self.assertGreaterEqual(excess, 0)
            self.assertLess(excess, basket // 10 ** 8 + 1)
            self.assertLess(rp.level_from(basket, ratio - 1), level)

    def test_a_figure_is_never_shown_a_thousandth_short(self):
        # 59.500 over a basket of 1774.269 points: whatever the ratio, the text must not read 59.499.
        basket, level = fp.raw("1774.269"), fp.raw("59.5")
        self.assertEqual(fp.show(rp.level_from(basket, rp.ratio_for(level, basket))), "59.500")

    def test_overflow_is_refused(self):
        with self.assertRaises(OverflowError):
            rp.level_from(3000 * fp.SCALE, 400000 * fp.SCALE)

    def test_a_ratio_needs_positive_figures(self):
        for level, basket in ((0, fp.SCALE), (fp.SCALE, 0)):
            with self.assertRaises(ValueError):
                rp.ratio_for(level, basket)


# A basket that rises, loses a fifth inside the second year and recovers: (week, level in points).
BASKET = ((100, 200.0), (126, 230.0), (152, 260.0), (178, 208.0), (204, 280.0), (230, 300.0))


def basket_level(week):
    """The test basket's level for a week, in counts of 0.00001: straight lines between its knots, flat outside."""
    if week <= BASKET[0][0]:
        return fp.raw(f"{BASKET[0][1]:.5f}")
    if week >= BASKET[-1][0]:
        return fp.raw(f"{BASKET[-1][1]:.5f}")
    right = next(index for index, (knot, _) in enumerate(BASKET) if knot >= week)
    (week0, level0), (week1, level1) = BASKET[right - 1], BASKET[right]
    return fp.raw(f"{level0 + (level1 - level0) * (week - week0) / (week1 - week0):.5f}")


class Basket:
    """The test basket in the form of a path."""
    excluded_weeks = frozenset()

    @staticmethod
    def level(week):
        return basket_level(week)


class RatioPath(unittest.TestCase):
    """A company with three year-ends on the test basket."""
    CLOSES = ((100, "50"), (152, "52"), (204, "42"))

    def setUp(self):
        knots = [Knot(week, rp.ratio_for(fp.raw(level), basket_level(week)), "direct", True, fp.raw("0.02"), None, None)
                 for week, level in self.CLOSES]
        self.path = rp.RelativePath("share", 1, knots, {}, {}, "A share", Basket)

    def test_the_share_meets_its_record_at_every_close(self):
        self.assertEqual([self.path.level(week) for week, _ in self.CLOSES], [fp.raw(level) for _, level in self.CLOSES])

    def test_between_closes_the_share_follows_its_exchange(self):
        # Week 178 is half way between the closes of weeks 152 and 204, and the basket is a fifth down.
        ratio = (52 / 260 + 42 / 280) / 2
        level = self.path.level(178) / fp.SCALE
        self.assertAlmostEqual(level, 208 * ratio, places=3)
        straight = (52 + 42) / 2
        self.assertLess(level, straight - 8)      # a straight line between the two year-ends would hide the fall

    def test_the_ratio_is_flat_before_the_first_and_after_the_last_close(self):
        first, last = self.path.knots[0].level, self.path.knots[-1].level
        self.assertEqual([self.path.ratio(week) for week in (60, 100)], [first, first])
        self.assertEqual([self.path.ratio(week) for week in (204, 230, 5000)], [last, last, last])
        self.assertAlmostEqual(self.path.level(230) / fp.SCALE, 300 * 42 / 280, places=3)

    def test_a_stretch_names_the_next_close_and_its_volatility(self):
        stretch = self.path.segment(120)
        self.assertEqual((stretch.week0, stretch.week1, stretch.anchor, stretch.sigma), (100, 152, 152, fp.raw("0.02")))
        self.assertEqual(self.path.segment(230).anchor, 0)   # after the last close nothing pulls the deviation

    def test_a_week_is_described_as_a_close_or_as_following_the_exchange(self):
        self.assertEqual(self.path.describe(152)["basis"], "direct")
        self.assertTrue(self.path.describe(152)["anchor"])
        self.assertEqual(self.path.describe(153)["basis"], "relative")
        self.assertFalse(self.path.describe(153)["anchor"])

    def test_weeks_count_from_the_same_monday_as_the_level_path(self):
        self.assertEqual(week_of(date(1945, 5, 21)), 0)
        self.assertEqual(week_of(date(1962, 12, 31)), 919)

    def test_the_last_close_of_each_block_of_years(self):
        # 1 January 1955 is a Saturday and 1 January 1960 a Friday: the last Friday before each.
        weeks = rp.block_end_weeks(week_of(date(1952, 1, 4)), week_of(date(1961, 1, 6)), 5)
        self.assertEqual([friday(week) for week in weeks], [date(1954, 12, 31), date(1959, 12, 25)])
        self.assertEqual(rp.block_end_weeks(weeks[0], weeks[1], 5), [])   # strictly between the two weeks


def pinned_ranges(volatility, apart, weeks, walks, seed, steps=60):
    """The range of each of many walks in the logarithm, pinned at two ends that far apart."""
    generator = random.Random(seed)
    count = weeks * steps
    sigma = volatility / math.sqrt(steps)
    out = []
    for _ in range(walks):
        free, total = [], 0.0
        for _ in range(count):
            total += generator.gauss(0, sigma)
            free.append(total)
        low = high = 0.0
        for index, value in enumerate(free, 1):
            point = value + (apart - total) * index / count
            low, high = min(low, point), max(high, point)
        out.append(high - low)
    return out


class PinnedWalk(unittest.TestCase):
    SIGMA, WEEKS = 0.03, 52

    def test_without_a_distance_the_range_is_that_of_a_bridge(self):
        self.assertAlmostEqual(rp.bridge_range(0, 0.2), 0.2 * math.sqrt(math.pi / 2))
        self.assertEqual(rp.bridge_range(0.4, 0), 0.4)

    def test_the_formula_gives_the_mean_range_of_simulated_walks(self):
        spread = self.SIGMA * math.sqrt(self.WEEKS)
        for apart in (0.0, math.log(1.2), math.log(1.8)):   # a flat year, a fifth up, Ford in 1959
            with self.subTest(apart=round(apart, 3)):
                ranges = pinned_ranges(self.SIGMA, apart, self.WEEKS, walks=300, seed=1958)
                self.assertAlmostEqual(sum(ranges) / len(ranges) / rp.bridge_range(apart, spread), 1, delta=0.04)

    def test_far_ends_join_the_series(self):
        below, above = rp.bridge_range(29.999, 1), rp.bridge_range(30.001, 1)
        self.assertAlmostEqual(above - below, 0.002, places=5)
        self.assertGreater(rp.bridge_range(500, 1), 500)   # no overflow

    def test_the_walk_adds_less_the_further_apart_its_ends(self):
        # What the walk adds falls steadily, and is close to spread^2 / distance once the ends are far apart.
        added = [rp.bridge_range(apart / 4, 1) - apart / 4 for apart in range(200)]
        self.assertTrue(all(before > after > 0 for before, after in zip(added, added[1:])))
        for apart in (6, 9, 15, 29):
            self.assertAlmostEqual((rp.bridge_range(apart, 1) - apart) * apart, 1, delta=3 / apart ** 2)

    def test_the_volatility_is_recovered_whatever_the_trend(self):
        periods = []
        for index, apart in enumerate((0.0, 0.1, 0.25, 0.4, 0.6)):
            periods += [(seen, apart, self.WEEKS) for seen in pinned_ranges(self.SIGMA, apart, self.WEEKS, 60, seed=index)]
        self.assertAlmostEqual(rp.pinned_volatility(periods) / self.SIGMA, 1, delta=0.05)

    def test_a_level_that_ranges_as_far_as_the_figures_leaves_nothing(self):
        self.assertEqual(rp.pinned_volatility([(0.30, 0.33, 52), (0.61, 0.61, 52)]), 0.0)
        self.assertEqual(rp.pinned_volatility([]), 0.0)
        self.assertGreater(rp.pinned_volatility([(0.30, 0.33, 52), (0.61, 0.40, 52)]), 0.0)   # the sum decides

    def test_bad_figures_are_refused(self):
        for arguments in ((-0.1, 0.2), (0.1, -0.2)):
            with self.assertRaises(ValueError):
                rp.bridge_range(*arguments)
        for period in ((-0.1, 0.1, 52), (0.1, -0.1, 52), (0.1, 0.1, 0)):
            with self.assertRaises(ValueError):
                rp.pinned_volatility([period])


@cache
def pack():
    return MarketData()


def shares(market):
    return sorted((key for key, asset in market.assets.items() if "relative" in asset), key=lambda key: market.assets[key]["slot"])


class PackShares(unittest.TestCase):
    """The company shares of the data pack."""

    def test_there_are_shares(self):
        self.assertIn("general-electric", shares(pack()))

    def test_every_close_on_the_path_is_met_to_the_thousandth(self):
        market = pack()
        for key in shares(market):
            path = market.path(key)
            on_path = [row for row in market.share_closes[key] if PATH_START <= week_of(row.day) <= week_of(market.coverage_end)]
            with self.subTest(asset=key):
                self.assertEqual(sorted(path.closes), path.anchors)
                self.assertEqual(len(path.closes), len(on_path))
                for week, level in path.closes.items():
                    excess = path.level(week) - level
                    self.assertTrue(0 <= excess <= 3, (week, excess))
                    self.assertEqual(er.round_price(path.level(week)), er.round_price(level))

    def test_a_close_is_the_published_figure_after_its_splits(self):
        market = pack()
        path = market.path("general-electric")
        # 87 1/2 at the end of 1953, before three splits of three, two and two for one, and one of two: 24 shares for one.
        week = week_of(date(1953, 12, 31))
        self.assertAlmostEqual(path.closes[week] / fp.SCALE / path.scale, 87.5 / 24, places=4)
        # 85 at the end of 1992, after every split.
        self.assertAlmostEqual(path.closes[week_of(date(1992, 12, 31))] / fp.SCALE / path.scale, 85, places=3)

    def test_the_share_starts_at_its_catalogued_points(self):
        market = pack()
        for key in shares(market):
            definition = market.assets[key]
            level = market.path(key).level(week_of(date.fromisoformat(definition["base_week"])))
            self.assertAlmostEqual(level / fp.SCALE, definition["initial_points"], places=4, msg=key)

    def test_knots_can_be_written_and_each_stretch_has_one_volatility(self):
        market = pack()
        years = market.catalog["engine"]["volatility_block_years"]
        for key in shares(market):
            path = market.path(key)
            with self.subTest(asset=key):
                for before, after in zip(path.knots, path.knots[1:]):
                    self.assertLess(before.week, after.week)
                    # A stretch ends inside the block it began in, or on the first close of the next one.
                    self.assertLessEqual(block_of(friday(after.week - 1), years), block_of(friday(before.week + 1), years))
                for knot in path.knots:
                    self.assertEqual(knot.sigma, round(path.bridge_volatility[block_of(friday(knot.week), years)] * fp.SCALE))
                    build_baselines.literal(knot.level)
                    build_baselines.literal(knot.sigma)

    def test_a_close_before_the_path_gives_the_first_stretch_its_slope(self):
        market = pack()
        electric, ford = market.path("general-electric"), market.path("ford-motor")
        self.assertEqual((electric.knots[0].week, electric.knots[0].anchor), (PATH_START, False))
        self.assertNotEqual(electric.knots[0].level, electric.knots[1].level)
        # Ford has no close before its first: the ratio is flat from its listing to the end of 1956.
        self.assertTrue(ford.knots[0].anchor)
        self.assertEqual(ford.ratio(ford.knots[0].week - 30), ford.knots[0].level)

    def test_volatilities_are_solved_from_three_ranges_or_borrowed(self):
        market = pack()
        floor = market.catalog["engine"]["minimum_weekly_volatility"]
        for key in shares(market):
            path = market.path(key)
            scale = market.assets[key]["relative"]["volatility_scale"]
            with self.subTest(asset=key):
                for block, rows in path.periods.items():
                    self.assertEqual(block in path.solved, len(rows) >= rp.MIN_RANGES)
                for block, value in path.bridge_volatility.items():
                    nearest = min(path.solved, key=lambda known: (abs(known - block), known))
                    self.assertEqual(value, max(floor, scale * path.solved[nearest]))
                    # A share moves by one to several percent a week. Its own part can be less: Standard Oil (New Jersey)
                    # kept so close to the line between its closes in 1960 to 1964 that about half a percent is left.
                    self.assertTrue(0.005 < value < 0.08, (block, value))

    def test_the_reference_engine_reads_the_same_level(self):
        market = pack()
        engine = er.Engine(market, fixed_seed=3)
        held = [asset for asset in engine.assets if asset.base is not None]
        self.assertEqual(len(held), len(shares(market)))
        first = week_of(date(1957, 1, 7))
        # Weeks go forward, as in a campaign: a stretch is loaded when the week passes its end.
        for week in range(first, first + 400, 7):
            for asset in held:
                self.assertEqual(engine.read_level(asset.base, week), asset.base.path.level(week))
                self.assertEqual(engine.read_level(asset, week), asset.path.level(week), (asset.slot, week))
        for asset in held:
            # A share with nothing loaded (its listing opens) in a week its exchange has already read.
            asset.segment = None
            self.assertEqual(engine.read_level(asset, first + 399), asset.path.level(first + 399))
        for asset in held:
            # A share read in a later week before its exchange is: the exchange's stretch is loaded for it.
            self.assertEqual(engine.read_level(asset, first + 460), asset.path.level(first + 460))

    def test_record_only_campaigns_close_on_the_level_and_others_meet_it_at_each_close(self):
        market = pack()
        start, end = date(1949, 5, 23), date(1962, 12, 31)
        record = er.Engine(market, fixed_seed=9, wiggle=False).run_weeks(start, end)
        campaign = er.Engine(market, fixed_seed=9).run_weeks(start, end)
        for key in shares(market):
            path = market.path(key)
            mine = [row for row in record if row.slot == path.slot]
            self.assertTrue(mine)
            self.assertTrue(all(row.close == er.round_price(path.level(row.week)) for row in mine), key)
            closes = [row for row in campaign if row.slot == path.slot]
            sourced = [row for row in closes if row.week in path.closes]
            self.assertGreater(len(sourced), 5)
            self.assertTrue(all(row.close == er.round_price(path.level(row.week)) for row in sourced), key)
            self.assertTrue(any(row.close != er.round_price(path.level(row.week)) for row in closes), key)


class YieldPath(unittest.TestCase):
    def setUp(self):
        self.knots = rp.yield_knots([(300, "4.5"), (248, "6"), (352, 3.25)])

    def test_knots_are_sorted_counts(self):
        self.assertEqual(self.knots, [rp.YieldKnot(248, 600000), rp.YieldKnot(300, 450000), rp.YieldKnot(352, 325000)])

    def test_a_straight_line_between_knots(self):
        self.assertEqual(rp.yield_at(self.knots, 274), 525000)
        self.assertEqual(rp.yield_at(self.knots, 300), 450000)
        self.assertEqual(rp.yield_at(self.knots, 313), fp.raw("4.1875"))

    def test_flat_outside_and_nothing_without_figures(self):
        self.assertEqual(rp.yield_at(self.knots, 100), 600000)
        self.assertEqual(rp.yield_at(self.knots, 900), 325000)
        self.assertEqual(rp.yield_at([], 300), 0)

    def test_bad_figures_are_refused(self):
        with self.assertRaises(ValueError):
            rp.yield_knots([(300, "4.5"), (300, "5")])
        with self.assertRaises(ValueError):
            rp.yield_knots([(300, "-1")])


if __name__ == "__main__":
    unittest.main()
