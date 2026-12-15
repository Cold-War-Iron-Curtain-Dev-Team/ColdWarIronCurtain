"""A company share as its exchange's basket times a ratio, and the yield path of an asset.

Pure functions for engine 4, so the pack compiler, the reference engine and the tests share one
definition. Nothing here reads the pack: callers pass the figures in.

1. Restating. A printed price is per share of its own day. Every figure is restated to the share
   after the company's last split, as history_path.restated does for IBM.
2. The ratio path. At the close of each week that has a published close of the company, the ratio
   is that close over the basket's historical level of the same week. Between two such weeks the
   ratio is a straight line, so the share moves with its exchange (a crash inside a year is there)
   and still meets its own record at every published close. Before the first knot and after the
   last one the ratio is flat.
3. The company's own volatility. A year's lowest and highest sale give a weekly volatility. The
   basket's volatility is taken out of it, because the share already moves with the basket; what
   is left drives the company's own deviation.
4. The yield path: percent a year at dated knots, a straight line between them, flat outside.

Game arithmetic (counts of hundred-thousandths, see fixedpoint.py) wherever the game will compute.
A ratio is kept in thousandths (RATIO_UNIT), which gives it eight decimals in the game's five.

Two estimates of volatility from a period's range, both for a price that moves as a random walk
in its logarithm:
- from the lowest and highest sale alone (Parkinson 1980). It takes the period's own trend for
  volatility, so a year in which a share doubles reads too high.
- from the opening, highest, lowest and closing sale (Rogers and Satchell 1991), which a trend
  does not disturb. Used wherever the opening and closing figures of the same shares are known.
Both read low when the extremes are sampled from few sales; the printed extremes are of every sale
of the year, so no correction is made. test_relative_path.py checks both on simulated walks.

Sources:
  M. Parkinson, "The Extreme Value Method for Estimating the Variance of the Rate of Return",
    The Journal of Business 53 (1980), no. 1, 61-65. doi:10.1086/296071
  L. C. G. Rogers and S. E. Satchell, "Estimating Variance From High, Low and Closing Prices",
    The Annals of Applied Probability 1 (1991), no. 4, 504-512. doi:10.1214/aoap/1177005835
"""

import math
from bisect import bisect_left
from collections import namedtuple

import fixedpoint as fp
from history_path import OPEN_END, Segment, level_in_segment

RATIO_UNIT = 1000
_UNIT = RATIO_UNIT * fp.SCALE
_LIMIT = 1 << 63
_RANGE = 4 * math.log(2)

Close = namedtuple("Close", "day value")
Action = namedtuple("Action", "day factor")
RatioKnot = namedtuple("RatioKnot", "week ratio level basket")
YieldKnot = namedtuple("YieldKnot", "week percent")


# ------------------------------------------------------------------------------------------- restating
def restated(closes, actions):
    """Figures per share after the last action: each is divided by the factors of the actions after its day.

    An action's factor is new shares for one old share (3 for a three-for-one split, 1.25 for a 25
    percent stock dividend). A figure dated on the action's own day is already per new share.
    """
    for action in actions:
        if action.factor <= 0:
            raise ValueError(f"The factor of the action of {action.day} is not positive.")
    out = []
    for close in closes:
        divisor = 1
        for action in actions:
            if action.day > close.day:
                divisor = divisor * action.factor
        out.append(close._replace(value=close.value / divisor))
    return out


# ------------------------------------------------------------------------------------------ ratio path
def level_from(basket, ratio):
    """The company's level as the game computes it: basket level x ratio / RATIO_UNIT, all counts of 0.00001."""
    if basket < 0 or ratio < 0:
        raise ValueError("A level and a ratio are never negative.")
    if basket * ratio >= _LIMIT:
        raise OverflowError("basket level x ratio leaves the game's 64-bit range; use a smaller scale for the share.")
    return fp.divide(fp.multiply(basket, ratio), _UNIT)


def ratio_for(level, basket):
    """The smallest ratio whose level_from is at least the wanted level.

    Never below: the game cuts a number to its shown decimals, so a level a hair under its figure
    would print one thousandth less. The excess is under basket / 10^8 points (nothing for a basket
    below 1000 points).
    """
    if level <= 0 or basket <= 0:
        raise ValueError("A ratio needs a positive level and a positive basket level.")
    ratio = -(-level * _UNIT // basket)       # level_from is basket x ratio / 10^8, cut to a whole count
    while level_from(basket, ratio) < level:
        ratio += 1
    while ratio > 1 and level_from(basket, ratio - 1) >= level:
        ratio -= 1
    return ratio


def ratio_knots(points, basket_level):
    """Knots of the ratio from the company's own levels.

    points: (week, level) with the level in counts of 0.00001, one per published close, any order.
    basket_level: the basket's historical level for a week, in the same counts (AssetPath.level).
    """
    weeks = [week for week, _ in points]
    if len(set(weeks)) != len(weeks):
        raise ValueError("Two published closes fall in the same week.")
    knots = []
    for week, level in sorted(points):
        basket = basket_level(week)
        knots.append(RatioKnot(week, ratio_for(level, basket), level, basket))
    return knots


def ratio_segment(knots, week):
    """The stretch of the ratio that holds a week, in the form the level path uses (flat outside the knots)."""
    if not knots:
        raise ValueError("A ratio path needs at least one knot.")
    weeks = [knot.week for knot in knots]
    index = bisect_left(weeks, week)
    if index == len(knots):
        last = knots[-1]
        return Segment(last.week, last.ratio, OPEN_END, last.ratio, 0, 0)
    knot = knots[index]
    if index == 0:
        return Segment(knot.week - 1, knot.ratio, knot.week, knot.ratio, 0, knot.week)
    before = knots[index - 1]
    return Segment(before.week, before.ratio, knot.week, knot.ratio, 0, knot.week)


def ratio_at(knots, week):
    return level_in_segment(ratio_segment(knots, week), week)


def company_level(knots, basket_level, week):
    """The company's historical level at the close of a week: the basket's level times the ratio of that week."""
    return level_from(basket_level(week), ratio_at(knots, week))


def residuals(knots, basket_level):
    """(week, computed level - published level) at every knot; all zero or a few counts above."""
    return [(knot.week, company_level(knots, basket_level, knot.week) - knot.level) for knot in knots]


# ------------------------------------------------------------------------------------------ volatility
def range_volatility(low, high, weeks, opening=None, closing=None):
    """Weekly volatility of a share from the range of its sales over a period of that many weeks.

    With the opening and closing sale of the same period the trend-free estimate is used; with the
    lowest and highest alone, the range estimate. Figures must be per the same share.
    """
    if not 0 < low <= high:
        raise ValueError("The lowest sale must be positive and not above the highest.")
    if weeks <= 0:
        raise ValueError("The period must have a positive length.")
    if opening is None or closing is None:
        return math.log(high / low) / math.sqrt(_RANGE * weeks)
    if not low <= opening <= high or not low <= closing <= high:
        raise ValueError("The opening and closing sale must lie inside the range.")
    variance = (math.log(high / closing) * math.log(high / opening)
                + math.log(low / closing) * math.log(low / opening))
    return math.sqrt(variance / weeks)


def pooled(volatilities):
    """One weekly volatility for a block of years from (volatility, weeks) of its periods: the mean of variances."""
    weeks = sum(span for _, span in volatilities)
    if weeks <= 0:
        raise ValueError("No period to pool.")
    return math.sqrt(sum(value * value * span for value, span in volatilities) / weeks)


def own_volatility(share, basket, floor):
    """The weekly volatility of the company's own deviation: the share's less the basket's, never under the floor.

    The share's changes are the basket's plus its own, taken as unrelated, so the variances add.
    """
    if min(share, basket, floor) < 0:
        raise ValueError("A volatility is never negative.")
    return math.sqrt(max(share * share - basket * basket, floor * floor))


# ----------------------------------------------------------------------------------------------- yield
def yield_knots(figures):
    """Knots of a yield path from (week, percent a year as a text or a number), in week order."""
    knots = sorted(YieldKnot(week, fp.raw(str(percent))) for week, percent in figures)
    weeks = [knot.week for knot in knots]
    if len(set(weeks)) != len(weeks):
        raise ValueError("Two yield figures fall in the same week.")
    if any(knot.percent < 0 for knot in knots):
        raise ValueError("A yield is never negative.")
    return knots


def yield_at(knots, week):
    """Percent a year at the close of a week, in counts of 0.00001: a straight line between knots, flat outside."""
    if not knots:
        return 0
    weeks = [knot.week for knot in knots]
    index = bisect_left(weeks, week)
    if index == len(knots):
        return knots[-1].percent
    if index == 0 or weeks[index] == week:
        return knots[index].percent
    before, after = knots[index - 1], knots[index]
    return level_in_segment(Segment(before.week, before.percent, after.week, after.percent, 0, 0), week)
