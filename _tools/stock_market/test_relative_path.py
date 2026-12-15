"""Tests of the company-share path: restating, the ratio to the basket, range volatility, the yield path."""

import math
import random
import unittest
from datetime import date
from fractions import Fraction

import fixedpoint as fp
import relative_path as rp
from history_path import week_of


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


class RatioPath(unittest.TestCase):
    """A company with three year-ends on the test basket."""

    def setUp(self):
        self.points = [(152, fp.raw("52")), (100, fp.raw("50")), (204, fp.raw("42"))]
        self.knots = rp.ratio_knots(self.points, basket_level)

    def test_knots_are_in_week_order_and_keep_their_figures(self):
        self.assertEqual([knot.week for knot in self.knots], [100, 152, 204])
        self.assertEqual([knot.level for knot in self.knots], [fp.raw("50"), fp.raw("52"), fp.raw("42")])

    def test_the_share_meets_its_record_at_every_close(self):
        self.assertEqual(rp.residuals(self.knots, basket_level), [(100, 0), (152, 0), (204, 0)])

    def test_between_closes_the_share_follows_its_exchange(self):
        # Week 178 is half way between the closes of weeks 152 and 204, and the basket is a fifth down.
        ratio = (52 / 260 + 42 / 280) / 2
        level = rp.company_level(self.knots, basket_level, 178) / fp.SCALE
        self.assertAlmostEqual(level, 208 * ratio, places=3)
        straight = (52 + 42) / 2
        self.assertLess(level, straight - 8)      # a straight line between the two year-ends would hide the fall

    def test_the_ratio_is_flat_before_the_first_and_after_the_last_close(self):
        self.assertEqual(rp.ratio_at(self.knots, 60), self.knots[0].ratio)
        self.assertEqual(rp.ratio_at(self.knots, 100), self.knots[0].ratio)
        self.assertEqual(rp.ratio_at(self.knots, 230), self.knots[-1].ratio)
        self.assertEqual(rp.ratio_at(self.knots, 5000), self.knots[-1].ratio)
        after = rp.company_level(self.knots, basket_level, 230) / fp.SCALE
        self.assertAlmostEqual(after, 300 * 42 / 280, places=3)

    def test_two_closes_in_one_week_are_refused(self):
        with self.assertRaises(ValueError):
            rp.ratio_knots([(100, fp.raw("50")), (100, fp.raw("51"))], basket_level)

    def test_an_empty_path_is_refused(self):
        with self.assertRaises(ValueError):
            rp.ratio_at([], 100)

    def test_weeks_count_from_the_same_monday_as_the_level_path(self):
        self.assertEqual(week_of(date(1945, 5, 21)), 0)
        self.assertEqual(week_of(date(1962, 12, 31)), 919)


def simulated_years(sigma_week, drift_year, years, steps, seed):
    """(opening, low, high, closing) of each of many years of a random walk in the logarithm."""
    generator = random.Random(seed)
    step_sigma = sigma_week * math.sqrt(52 / steps)
    step_drift = drift_year / steps
    out = []
    for _ in range(years):
        value = low = high = 0.0
        for _ in range(steps):
            value += step_drift + generator.gauss(0, step_sigma)
            low, high = min(low, value), max(high, value)
        out.append((1.0, math.exp(low), math.exp(high), math.exp(value)))
    return out


class RangeVolatility(unittest.TestCase):
    SIGMA = 0.03
    YEARS, STEPS = 300, 2000

    def estimates(self, drift, trend_free):
        figures = simulated_years(self.SIGMA, drift, self.YEARS, self.STEPS, seed=1957)
        return rp.pooled([(rp.range_volatility(low, high, 52, opening if trend_free else None,
                                               closing if trend_free else None), 52)
                          for opening, low, high, closing in figures])

    def test_both_estimates_recover_a_walk_without_trend(self):
        self.assertAlmostEqual(self.estimates(0.0, False) / self.SIGMA, 1, delta=0.08)
        self.assertAlmostEqual(self.estimates(0.0, True) / self.SIGMA, 1, delta=0.08)

    def test_a_trend_inflates_the_range_estimate_only(self):
        # A share that rises by half in a year (a trend of ln 1.5), as Chrysler in 1949 to 1952 or Ford in 1961.
        trend = math.log(1.5)
        self.assertGreater(self.estimates(trend, False) / self.SIGMA, 1.25)
        self.assertAlmostEqual(self.estimates(trend, True) / self.SIGMA, 1, delta=0.08)

    def test_a_printed_year(self):
        # General Electric in 1962: opening 75 1/4, lowest 54 1/4, highest 78 1/2, closing 76 3/4.
        low, high = 54.25, 78.5
        by_range = rp.range_volatility(low, high, 52)
        self.assertAlmostEqual(by_range, math.log(high / low) / math.sqrt(4 * math.log(2) * 52))
        free = rp.range_volatility(low, high, 52, opening=75.25, closing=76.75)
        self.assertAlmostEqual(free * free * 52, math.log(high / 76.75) * math.log(high / 75.25)
                               + math.log(low / 76.75) * math.log(low / 75.25))

    def test_figures_out_of_order_are_refused(self):
        for arguments in ((0, 10, 52), (12, 10, 52), (5, 10, 0)):
            with self.assertRaises(ValueError):
                rp.range_volatility(*arguments)
        with self.assertRaises(ValueError):
            rp.range_volatility(5, 10, 52, opening=11, closing=8)

    def test_pooling_is_the_mean_of_variances_by_length(self):
        self.assertAlmostEqual(rp.pooled([(0.02, 52), (0.04, 52)]), math.sqrt((0.0004 + 0.0016) / 2))
        self.assertAlmostEqual(rp.pooled([(0.02, 13), (0.04, 39)]), math.sqrt((0.0004 * 13 + 0.0016 * 39) / 52))

    def test_own_volatility_takes_the_basket_out(self):
        self.assertAlmostEqual(rp.own_volatility(0.05, 0.03, 0.004), 0.04)
        self.assertEqual(rp.own_volatility(0.02, 0.03, 0.004), 0.004)   # a share calmer than its basket: the floor
        with self.assertRaises(ValueError):
            rp.own_volatility(-0.01, 0.03, 0.004)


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
