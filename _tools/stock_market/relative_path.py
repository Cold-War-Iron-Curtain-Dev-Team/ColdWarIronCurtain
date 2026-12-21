"""A company share as its exchange's basket times a ratio, and the yield path of an asset.

Functions for engine 4, so the pack compiler, the reference engine and the tests share one definition.
Only build_relative_path reads the pack; the rest take their figures from the caller.

1. Restating. A printed price is per share of its own day. Every figure is restated to the share
   after the company's last split, as history_path.restated does for IBM.
2. The ratio path. At the close of each week that has a published close of the company, the ratio
   is that close over the basket's historical level of the same week. Between two such weeks the
   ratio is a straight line, so the share moves with its exchange (a crash inside a year is there)
   and still meets its own record at every published close. Before the first knot and after the
   last one the ratio is flat.
3. The company's own volatility, from the lowest and highest sale of each year (below).
4. The yield path: percent a year at dated knots, a straight line between them, flat outside.

What the share takes from its exchange is the exchange's record, week by week: its level is the
basket's historical level times the ratio. It does not take the basket's own deviation in a campaign.
If it did, it would miss its published closes, because the basket's deviation is pulled to zero on the
basket's sourced weeks, not on the share's. So the share has a deviation of its own, pulled to zero at
each of its closes. Events and growth at the host reach every listing of the host, the share included
(links.py).

The volatility of that deviation. Between two published closes the share's price in a campaign is a
walk pinned at both ends: its level (the exchange's record times the ratio) plus a deviation that
starts and ends at zero. The pages print each year's lowest and highest sale. The deviation's weekly
volatility is the one at which the pinned walk is expected to range as far as the share did. For a
walk in the logarithm pinned at two ends d apart, with volatility v over n weeks and s = v sqrt(n), the
highest point m satisfies P(max >= m) = exp(-2 (m - a)(m - b) / s^2) above both ends a and b, and so

    expected range = d + s sqrt(2 pi) exp(d^2 / 2 s^2) (1 - Phi(d / s)),

which is sqrt(pi / 2) s for d = 0. For d the range of the level itself over the period is taken, so a
swing the exchange's record already gives the share is not counted again. One volatility is solved
for each block of years, from the sum of its years. test_relative_path.py checks the formula and the
solution on simulated walks.

Two estimates in common use were tried first and dropped. The range estimate of Parkinson (1980)
takes a year's trend for volatility: a share that rises by half in a year reads a quarter too high,
and the trend is already in the level. The estimate of Rogers and Satchell (1991) is free of the
trend, but from a single period it is very wide: a year that opens at its lowest sale and closes at its
highest reads close to zero (Ford in 1958: 0.8 percent a week).

Game arithmetic (counts of hundred-thousandths, see fixedpoint.py) wherever the game will compute.
A ratio is kept in thousandths (RATIO_UNIT), which gives it eight decimals in the game's five.

Sources of the two estimates that were dropped:
  M. Parkinson, "The Extreme Value Method for Estimating the Variance of the Rate of Return",
    The Journal of Business 53 (1980), no. 1, 61-65. doi:10.1086/296071
  L. C. G. Rogers and S. E. Satchell, "Estimating Variance From High, Low and Closing Prices",
    The Annals of Applied Probability 1 (1991), no. 4, 504-512. doi:10.1214/aoap/1177005835
"""

import math
from bisect import bisect_left
from collections import namedtuple
from datetime import date, timedelta
from fractions import Fraction

import fixedpoint as fp
from history_path import (
    PATH_START,
    AssetPath,
    Knot,
    Segment,
    block_of,
    friday,
    level_in_segment,
    monday,
    week_of,
)
from market_data import iso_date

RATIO_UNIT = 1000
_UNIT = RATIO_UNIT * fp.SCALE
_LIMIT = 1 << 63
_FAR = 30.0  # ends this many spreads apart: the walk adds what the series below gives
MIN_RANGES = 3  # a block of years needs this many ranges: one year's range says little about a week's change

Close = namedtuple("Close", "day value")
Action = namedtuple("Action", "day factor")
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


# ------------------------------------------------------------------------------------------ volatility
def bridge_range(apart, spread):
    """The expected range of a walk pinned at two ends: their distance plus what the walk adds.

    apart: the distance between the ends, in the logarithm. spread: volatility x sqrt(time), the
    standard deviation the walk would reach if its end were free.
    """
    if apart < 0 or spread < 0:
        raise ValueError("A distance and a spread are never negative.")
    if spread == 0:
        return apart
    ratio = apart / spread
    if ratio > _FAR:
        # exp(x^2 / 2) (1 - Phi(x)) sqrt(2 pi) = 1 / x - 1 / x^3 + 3 / x^5 - ...
        tail = 1 / ratio - 1 / ratio ** 3 + 3 / ratio ** 5
    else:
        # 1 - Phi(x) as erfc(x / sqrt 2) / 2: taken from Phi it is lost in rounding from about x = 8.
        tail = math.sqrt(math.pi / 2) * math.exp(ratio * ratio / 2) * math.erfc(ratio / math.sqrt(2))
    return apart + spread * tail


def pinned_volatility(periods):
    """The weekly volatility at which pinned walks are expected to range as far as the figures did, in sum.

    periods: (range seen, range of the level itself, weeks), the two ranges in the logarithm. Nothing
    (zero) when the level alone already ranges as far as the figures.
    """
    for seen, level, weeks in periods:
        if seen < 0 or level < 0 or weeks <= 0:
            raise ValueError("A range is never negative and a period has a positive length.")
    wanted = sum(seen for seen, _, _ in periods)

    def expected(volatility):
        return sum(bridge_range(level, volatility * math.sqrt(weeks)) for _, level, weeks in periods)

    if not periods or expected(0.0) >= wanted:
        return 0.0
    low, high = 0.0, 1.0
    while expected(high) < wanted:
        high *= 2
    for _ in range(60):
        middle = (low + high) / 2
        if expected(middle) < wanted:
            low = middle
        else:
            high = middle
    return (low + high) / 2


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


# -------------------------------------------------------------------------------- a share in the pack
class RelativePath(AssetPath):
    """The path of a company share: knots of the ratio of its level to its exchange's.

    It has the form of a level path, so the tree writer and the reference engine take it as it is. A
    knot's level is the ratio in thousandths, its sigma the weekly volatility of the share's own
    deviation, and an anchor is a week with a published close of the share.
    """

    def __init__(self, asset, slot, knots, target, bridge, name, base):
        super().__init__(asset, slot, knots, target, bridge, base.excluded_weeks, name)
        self.base = base

    def ratio(self, week):
        return level_in_segment(self.segment(week), week)

    def level(self, week):
        """The historical level at the close of a week: the exchange's level times the ratio, as the game computes it."""
        return level_from(self.base.level(week), self.ratio(week))

    def describe(self, week):
        index = min(bisect_left(self.weeks, week), len(self.knots) - 1)
        knot = self.knots[index]
        exact = knot.week == week and knot.anchor
        return {
            "week": week, "week_starting": monday(week).isoformat(),
            "level_points": self.level(week) / fp.SCALE,
            "basis": knot.basis if exact else "relative",
            "anchor": exact,
            "series": None, "source": knot.source if exact else None,
        }


def block_end_weeks(first, last, years):
    """The last weekly close of every block of years that ends strictly between two weeks."""
    weeks = []
    for year in range(block_of(friday(first), years) + years, friday(last).year + 1, years):
        week = week_of(date(year, 1, 1) - timedelta(days=1))
        if friday(week) >= date(year, 1, 1):
            week -= 1
        if first < week < last:
            weeks.append(week)
    return weeks


def share_periods(ranges, level, first_week, years):
    """{block: [(range seen, range of the level, weeks)]} for the ranges that lie on the path.

    level: the share's historical level for a week (counts). A period runs from the weekly close
    before its first day to the close of the week of its last day.
    """
    periods = {}
    for row in ranges:
        start, end = week_of(row.start), week_of(row.end)
        if start - 1 < first_week:
            continue  # the exchange's record does not reach back to the start of this period
        values = [level(week) for week in range(start - 1, end + 1)]
        periods.setdefault(block_of(date(row.year, 7, 1), years), []).append(
            (math.log(float(row.high) / float(row.low)), math.log(max(values) / min(values)), end - start + 1))
    return periods


def build_relative_path(market, asset):
    """The path of a company share from its published closes, its corporate actions and its exchange's path."""
    definition = market.assets[asset]
    relative = definition["relative"]
    base = market.path(relative["base"])
    engine = market.catalog["engine"]
    years = engine["volatility_block_years"]
    first_week, last_week = PATH_START, week_of(market.coverage_end)
    rate = base.exchange.value if base.exchange else (lambda day: 1.0)

    actions = [Action(iso_date(event["date"]), Fraction(str(event["factor"])))
               for event in definition.get("corporate_actions", {}).get("events", [])]
    rows = market.share_closes[asset]
    figures = restated([Close(row.day, Fraction(row.value)) for row in rows], actions)
    # A dated close stands for the weekly close of its week, as a quarter's last close does for IBM.
    dated = sorted(((week_of(row.day), float(figure.value) / rate(row.day), row) for row, figure in zip(rows, figures)),
                   key=lambda item: item[0])
    weeks = [week for week, _, _ in dated]
    if len(set(weeks)) != len(weeks):
        raise ValueError(f"Two published closes of {asset} fall in the same week.")
    if not any(first_week <= week <= last_week for week in weeks):
        raise ValueError(f"{asset} has no published close on the path the game runs.")

    def base_points(week):
        """The exchange's level in points: the game's own figure on its path, the record's before it."""
        return base.level(week) / fp.SCALE if week >= first_week else base.dollars(friday(week))

    # The ratio before the share is given its scale, as a line through the closes, flat outside them.
    raw = [dollars / base_points(week) for week, dollars, _ in dated]

    def raw_at(week):
        right = bisect_left(weeks, week)
        if right == 0:
            return raw[0]
        if right == len(weeks):
            return raw[-1]
        share = (week - weeks[right - 1]) / (weeks[right] - weeks[right - 1])
        return raw[right - 1] + (raw[right] - raw[right - 1]) * share

    base_week = week_of(iso_date(definition["base_week"]))
    if not first_week <= base_week <= last_week:
        raise ValueError(f"The base week of {asset} is not on the path the game runs.")
    scale = definition["initial_points"] / (base_points(base_week) * raw_at(base_week))  # points per dollar

    entries, levels = {}, {}  # week -> (ratio, basis, anchor, source); week -> the close in points
    for week, dollars, row in dated:
        if first_week <= week <= last_week:
            levels[week] = round(dollars * scale * fp.SCALE)
            entries[week] = (ratio_for(levels[week], base.level(week)), "direct", True, row.source)
    if weeks[0] < first_week and first_week not in entries:
        # The last close before the path begins gives the ratio its slope up to the first close on it.
        entries[first_week] = (round(raw_at(first_week) * scale * _UNIT), "interpolated", False, None)
    for week in block_end_weeks(min(entries), max(entries), years):
        if week not in entries:
            # A knot at the end of a block of years keeps each stretch inside one block's volatility.
            known = sorted(entries)
            right = bisect_left(known, week)
            before, after = known[right - 1], known[right]
            line = Segment(before, entries[before][0], after, entries[after][0], 0, 0)
            entries[week] = (level_in_segment(line, week), "interpolated", False, None)

    name, slot = definition["name"], definition["slot"]
    draft = RelativePath(asset, slot, [Knot(week, ratio, basis, anchor, 0, None, source)
                                       for week, (ratio, basis, anchor, source) in sorted(entries.items())],
                         {}, {}, name, base)
    sourced = draft.anchors
    periods = share_periods(market.share_ranges[asset], draft.level, first_week, years)
    usable = {block: pinned_volatility(rows) for block, rows in periods.items() if len(rows) >= MIN_RANGES}
    if not usable:
        raise ValueError(f"Too few ranges to estimate a volatility for {asset}.")
    # One volatility for the share's deviation in each block of years; a block with too few ranges
    # borrows the nearest block's.
    floor, own_scale = engine["minimum_weekly_volatility"], relative.get("volatility_scale", 1)
    volatility = {block: max(floor, own_scale * usable[min(usable, key=lambda known: (abs(known - block), known))])
                  for block in range(block_of(monday(first_week), years), block_of(market.coverage_end, years) + years, years)}
    knots = [knot._replace(sigma=round(volatility[block_of(friday(knot.week), years)] * fp.SCALE)) for knot in draft.knots]
    if any(knot.level <= 0 or knot.sigma <= 0 for knot in knots):
        raise ValueError(f"A knot of {asset} has no positive ratio or volatility.")
    path = RelativePath(asset, slot, knots, volatility, volatility, name, base)
    for week in range(first_week, last_week + 1):
        if path.level(week) <= 0:   # also the test that basket x ratio stays in the game's range
            raise ValueError(f"The level of {asset} is not positive in week {week}.")
    # What the knots were made from, for the fidelity report and the tests.
    path.scale, path.exchange, path.par_changes = scale, base.exchange, base.par_changes
    path.first_sourced, path.fit = friday(sourced[0]), 0.0
    path.closes = levels
    path.periods, path.solved = periods, usable
    return path
