"""Turn the published observations into one weekly level path per asset.

The game reads a path as knots: (week, level in quote points).
Between two knots the historical level is a straight line. A knot that comes
from a published figure is an anchor: there the campaign's own random
deviation is pinned to zero, so every campaign passes through it.

Steps, all in this file:
1. Chain the catalogued series of an asset onto one scale (link factors from
   the periods where two series overlap).
2. Give every published figure a place on the weekly grid. A closing value sits
   in its own week. A period average does not belong to any one day, so its
   knot (at the middle of the period) is solved for: the path through all knots
   must reproduce every published average. A first solution takes straight
   lines between knots; it is then corrected against the path the game really
   follows (weekly closes, five sessions a week), until the trading days of
   each period average to the published figure.
3. Convert to US dollars with the exchange-rate path built the same way, with
   par-value changes as one-week steps.
4. Scale to the catalogued lot price in the base week, add knots where a
   straight line would stray from a constant-growth line, and attach the
   weekly volatility that the campaign's deviation uses in each stretch.

A reference price (gold, a currency against the dollar) has a path of the same
form. While its price was official it is that price, flat from change to change,
with no volatility: every campaign prints the same figure. From the day the
market set it, its published monthly averages are fitted as in step 2. Its
points are the price itself: dollars an ounce, US cents for the unit quoted.

A week is counted from the Monday of 21 May 1945 (week 0), as in the game.
"""

import math
from bisect import bisect_left
from collections import namedtuple
from datetime import date, timedelta
from decimal import Decimal

import fixedpoint as fp
from market_data import iso_date

EPOCH = date(1945, 5, 21)
EPOCH_GAME_DAY = EPOCH.toordinal() - 1  # the game's day count: 0 is Monday 1 January of year 1
PATH_START = (date(1949, 3, 28) - EPOCH).days // 7
OPEN_END = 99999  # week1 of the stretch after the last knot
WORKING = 1.5  # variance of changes of point values over that of changes of period averages
FIT_PASSES, FIT_TOLERANCE = 200, 1e-10  # correction of the average-derived knots on the game's path

Node = namedtuple("Node", "day value fixed anchor basis series source")
Knot = namedtuple("Knot", "week level basis anchor sigma series source")
Segment = namedtuple("Segment", "week0 level0 week1 level1 sigma anchor")


def week_of(day):
    return (day - EPOCH).days // 7


def monday(week):
    return EPOCH + timedelta(weeks=week)


def friday(week):
    return EPOCH + timedelta(days=7 * week + 4)


def last_close_before(day):
    """The last week whose Friday close comes before a day."""
    week = week_of(day - timedelta(days=1))
    return week - 1 if friday(week) >= day else week


def game_day(day):
    return day.toordinal() - 1


def middle(start, end):
    return start + (end - start) / 2


def close_week(observation):
    """The week whose Friday close stands for a closing value."""
    if (observation.end - observation.start).days < 8:
        return week_of(observation.end)
    # A month-end close: the Friday nearest the last day of the period.
    week = week_of(observation.end)
    return week - 1 if observation.end.weekday() < 2 else week


def period_mean(observations, start, end):
    """Mean of a series over the observations lying inside [start, end]."""
    inside = [item for item in observations if start <= item.start and item.end <= end]
    if not inside:
        raise ValueError(f"No observations of {observations[0].series} between {start} and {end}.")
    if inside[0].kind == "close":
        return sum(float(item.value) for item in inside) / len(inside)
    days = [(item.end - item.start).days + 1 for item in inside]
    return sum(float(item.value) * weight for item, weight in zip(inside, days)) / sum(days)


def restated(market, asset, item):
    """A chain item's figures; per-share figures restated to the share after the asset's last corporate action."""
    rows = market.observations[item["series"]]
    if not item.get("per_share"):
        return rows
    events = market.assets[asset]["corporate_actions"]["events"]
    restated_rows = []
    for row in rows:
        divisor = Decimal(1)
        for event in events:
            if iso_date(event["date"]) > row.end:
                divisor *= Decimal(str(event["factor"]))
        restated_rows.append(row._replace(value=row.value / divisor))
    return restated_rows


def reference_points(reference, item):
    """A reference price in quote points: an official one (a catalogue entry) or a published average."""
    if isinstance(item, dict) and "price" in item:
        return float(item["price"])
    value = item["units_per_usd"] if isinstance(item, dict) else item.value
    if "units" in reference:  # a currency, published as units per dollar: US cents for so many units of it
        return 100 * reference["units"] / float(value)
    return float(value)


def official_nodes(market, asset):
    """The official price of a reference asset: a node at the first and the last weekly close of each stretch."""
    reference = market.assets[asset]["reference"]
    days = [iso_date(item["from"]) for item in reference["official"]]
    nodes = []
    for item, day, end in zip(reference["official"], days, [*days[1:], iso_date(reference["market_from"])]):
        first, last = max(PATH_START, last_close_before(day) + 1), last_close_before(end)
        nodes += [Node(friday(week), reference_points(reference, item), True, True, "official", None, item["source"])
                  for week in sorted({first, last}) if first <= last]
    return nodes


def chain_observations(market, asset):
    """The asset's published figures on one scale: (observation, scaled value, basis) in date order."""
    reference = market.assets[asset].get("reference")
    if reference:
        return [(row, reference_points(reference, row), "direct") for row in market.observations[reference["series"]]
                if row.start >= iso_date(reference["market_from"])]
    chain = market.assets[asset]["chain"]
    factors, selections = [], []
    for index, item in enumerate(chain):
        rows = restated(market, asset, item)
        start = iso_date(item.get("from", "0001-01-01"))
        until = iso_date(item.get("until", "9999-12-31"))
        chosen = [row for row in rows if start <= row.start and row.end < until] if rows and rows[0].kind == "average" \
            else [row for row in rows if start <= row.end < until]
        if not chosen:
            raise ValueError(f"The chain of {asset} selects nothing from {item['series']}.")
        earlier = [i for i in range(index) if chain[i]["series"] == item["series"]]
        if index == 0:
            factor = 1.0
        elif "link" not in item and earlier:
            factor = factors[earlier[0]]
        elif item.get("link") == "adjacent":
            factor = factors[-1] * float(selections[-1][-1].value) / float(chosen[0].value)
        elif "link" in item:
            window = [iso_date(day) for day in item["link"]]
            before = restated(market, asset, chain[index - 1])
            factor = factors[-1] * period_mean(before, *window) / period_mean(rows, *window)
        else:
            raise ValueError(f"Chain item {index} of {asset} needs a link.")
        factors.append(factor)
        selections.append(chosen)
    return [(row, float(row.value) * factor, item["basis"])
            for item, factor, chosen in zip(chain, factors, selections) for row in chosen]


class Line:
    """A piecewise-linear path through nodes, flat beyond both ends."""

    def __init__(self, nodes):
        self.nodes = sorted(nodes, key=lambda node: node.day)
        self.days = [node.day for node in self.nodes]
        if len(set(self.days)) != len(self.days):
            raise ValueError("Two nodes on one day.")

    def weights(self, day):
        """[(node index, weight)] that give the path's value on a day."""
        right = bisect_left(self.days, day)
        if right == 0:
            return [(0, 1.0)]
        if right == len(self.days):
            return [(right - 1, 1.0)]
        if self.days[right] == day:
            return [(right, 1.0)]
        left = right - 1
        share = (day - self.days[left]).days / (self.days[right] - self.days[left]).days
        return [(left, 1.0 - share), (right, share)]

    def value(self, day, values=None):
        values = values or [node.value for node in self.nodes]
        return sum(values[index] * weight for index, weight in self.weights(day))


def solve_averages(fixed, averages):
    """Place one knot per period average so that the straight-line path through all nodes reproduces each average.

    fixed: nodes whose value is known. averages: [(start, end, value, basis, series, source)].
    Returns all nodes in date order with every value filled in.
    """
    nodes = list(fixed)
    owners = {}
    for start, end, value, basis, series, source in averages:
        day = friday(week_of(middle(start, end)))
        if not start <= day <= end:
            raise ValueError(f"The knot of the period {start} to {end} falls outside it.")
        owners[day] = (start, end, value)
        nodes.append(Node(day, None, False, True, basis, series, source))
    line = Line(nodes)
    unknown = [index for index, node in enumerate(line.nodes) if node.value is None]
    position = {index: row for row, index in enumerate(unknown)}
    size = len(unknown)
    lower, diagonal, upper, right = [0.0] * size, [0.0] * size, [0.0] * size, [0.0] * size
    for row, index in enumerate(unknown):
        start, end, value = owners[line.nodes[index].day]
        days = (end - start).days + 1
        right[row] = value
        for offset in range(days):
            for node, weight in line.weights(start + timedelta(days=offset)):
                weight /= days
                if line.nodes[node].value is not None:
                    right[row] -= weight * line.nodes[node].value
                elif position[node] == row:
                    diagonal[row] += weight
                elif position[node] == row - 1:
                    lower[row] += weight
                elif position[node] == row + 1:
                    upper[row] += weight
                else:
                    raise ValueError("A period reaches past its neighbouring knots.")
    # Thomas algorithm; the system is diagonally dominant.
    for row in range(1, size):
        ratio = lower[row] / diagonal[row - 1]
        diagonal[row] -= ratio * upper[row - 1]
        right[row] -= ratio * right[row - 1]
    solution = [0.0] * size
    for row in range(size - 1, -1, -1):
        after = upper[row] * solution[row + 1] if row + 1 < size else 0.0
        solution[row] = (right[row] - after) / diagonal[row]
    if any(value <= 0 for value in solution):
        raise ValueError("A solved knot is not positive.")
    return [node._replace(value=solution[position[index]]) if node.value is None else node
            for index, node in enumerate(line.nodes)]


def local_nodes(market, asset):
    fixed, averages = official_nodes(market, asset) if "reference" in market.assets[asset] else [], []
    for row, value, basis in chain_observations(market, asset):
        if row.kind == "close":
            fixed.append(Node(friday(close_week(row)), value, True, True, basis, row.series, row.source))
        else:
            averages.append((row.start, row.end, value, basis, row.series, row.source))
    return solve_averages(fixed, averages)


def par_changes(market, asset):
    """Dates on which a catalogued rate steps: the par value of the asset's currency, or its own official price."""
    definition = market.assets[asset]
    values = (definition["reference"]["official"] if "reference" in definition
              else market.catalog["currencies"][definition["currency"]].get("par_values", []))
    return [iso_date(item["from"]) for item in values[1:]]


def moves_from(market, asset):
    """The day from which the market moves a reference price: until then it stands still in every campaign."""
    reference = market.assets[asset]["reference"]
    return iso_date(reference.get("moves_from", reference["market_from"]))


def exchange_nodes(market, currency):
    """Units of the currency per US dollar: par values as steps, then the solved monthly averages."""
    definition = market.catalog["currencies"][currency]
    rows = market.observations[definition["series"]]
    pars = [(iso_date(item["from"]), float(item["units_per_usd"]), item["source"])
            for item in definition["par_values"]]
    changes = [day for day, _, _ in pars[1:]]
    fixed = []
    if pars and (not rows or pars[0][0] < rows[0].start):
        fixed.append(Node(friday(PATH_START), pars[0][1], True, False, "par-value", None, pars[0][2]))
    for (_, old, _), (day, new, source) in zip(pars, pars[1:]):
        # The last weekly close before the change, and the first one after it.
        before = last_close_before(day)
        month_before = [row for row in rows if row.end < day and (day - row.end).days < 45]
        fixed.append(Node(friday(before), float(month_before[-1].value) if month_before else old,
                          True, False, "par-value", None, source))
        fixed.append(Node(friday(before + 1), new, True, False, "par-value", None, source))
    averages = [(row.start, row.end, float(row.value), "exchange-rate", row.series, row.source)
                for row in rows if not any(row.start <= day <= row.end for day in changes)]
    # A step node may sit in the month after the change; that month's average would fight it.
    steps = {node.day for node in fixed}
    averages = [item for item in averages if not any(item[0] <= day <= item[1] for day in steps)]
    return solve_averages(fixed, averages)


class AssetPath:
    base = None  # the path of a company share names the path its ratio multiplies (relative_path.RelativePath)
    still = None  # of a reference price: the last week in which it stands at its official price in every campaign

    def __init__(self, asset, slot, knots, target, bridge, excluded, name):
        self.asset, self.slot, self.knots, self.name = asset, slot, knots, name
        self.target_volatility, self.bridge_volatility = target, bridge
        self.excluded_weeks = excluded  # weeks whose move is a par-value step, kept out of volatility figures
        self.weeks = [knot.week for knot in knots]
        self.anchors = [knot.week for knot in knots if knot.anchor]

    def segment(self, week):
        """The stretch the game loads for a week: the knot at or after it and the knot before."""
        index = bisect_left(self.weeks, week)
        if index == len(self.knots):
            last = self.knots[-1]
            return Segment(last.week, last.level, OPEN_END, last.level, last.sigma, 0)
        knot = self.knots[index]
        position = bisect_left(self.anchors, knot.week)
        anchor = self.anchors[position] if position < len(self.anchors) else 0
        if index == 0:
            return Segment(knot.week - 1, knot.level, knot.week, knot.level, knot.sigma, anchor)
        before = self.knots[index - 1]
        return Segment(before.week, before.level, knot.week, knot.level, knot.sigma, anchor)

    def level(self, week):
        """The historical level at the close of a week, in the game's arithmetic (a count of 0.00001)."""
        return level_in_segment(self.segment(week), week)

    def describe(self, week):
        index = min(bisect_left(self.weeks, week), len(self.knots) - 1)
        knot = self.knots[index]
        exact = knot.week == week
        return {
            "week": week, "week_starting": monday(week).isoformat(),
            "level_points": self.level(week) / fp.SCALE,
            "basis": knot.basis if exact else "interpolated",
            "anchor": exact and knot.anchor,
            "series": knot.series if exact else None, "source": knot.source if exact else None,
        }


def level_in_segment(segment, week):
    rise = fp.subtract(segment.level1, segment.level0)
    run = fp.multiply(rise, (week - segment.week0) * fp.SCALE)
    return fp.add(segment.level0, fp.divide(run, (segment.week1 - segment.week0) * fp.SCALE))


def conversion_path(market):
    definition = market.catalog["conversion"]
    rows = market.observations[definition["series"]]
    periods = [(row.start, row.end, float(row.value), "direct", row.series, row.source) for row in rows]
    factor = definition["reference_level"] * definition["treasury_scale"]
    knots = [Knot(week_of(node.day), round(factor / node.value * fp.SCALE), "direct",
                  False, 0, node.series, node.source) for node in solve_averages([], periods)]
    return AssetPath("treasury-conversion", None, knots, {}, {}, set(), "Treasury conversion")


def block_of(day, years):
    return day.year - day.year % years


def observed_volatility(market, asset, exchange, changes, start=None, end=None):
    """{block: (weekly volatility, changes used)} from the changes between consecutive published figures.

    A change is counted where its later figure falls, and only inside [start, end] when given.
    """
    years = market.catalog["engine"]["volatility_block_years"]
    sums = {}
    previous = None
    for row, value, _ in chain_observations(market, asset):
        day = middle(row.start, row.end) if row.kind == "average" else row.end
        dollars = value / exchange.value(day) if exchange else value
        inside = (start is None or previous is None or previous[1] >= start) and (end is None or day <= end)
        if previous and inside and previous[0].series == row.series \
                and not any(previous[1] < step <= row.end for step in changes):
            weeks = (day - previous[1]).days / 7
            factor = WORKING if row.kind == "average" else 1.0
            total = sums.setdefault(block_of(day, years), [0.0, 0.0, 0])
            total[0] += math.log(dollars / previous[2]) ** 2 * factor
            total[1] += weeks
            total[2] += 1
        previous = (row, day, dollars)
    return {block: (math.sqrt(total[0] / total[1]), total[2]) for block, total in sums.items()}


def target_volatility(market, asset, exchange, changes):
    """Weekly volatility per block of years; a block with too few figures borrows the nearest block's."""
    years = market.catalog["engine"]["volatility_block_years"]
    start = moves_from(market, asset) if "reference" in market.assets[asset] else monday(PATH_START)
    observed = observed_volatility(market, asset, exchange, changes, start=start)
    usable = {block: value for block, (value, count) in observed.items() if count >= 8}
    if not usable:
        raise ValueError(f"Too few observations to estimate a volatility for {asset}.")
    first = block_of(monday(PATH_START), years)
    last = block_of(market.coverage_end, years)
    floor = market.catalog["engine"]["minimum_weekly_volatility"]
    scale = market.assets[asset]["volatility_scale"]
    return {block: max(floor, scale * usable[min(usable, key=lambda known: (abs(known - block), known))])
            for block in range(first, last + years, years)}


def trading_days(start, end):
    day = start
    while day <= end:
        if day.weekday() < 5:
            yield day
        day += timedelta(days=1)


def session_value(weeks, levels, day):
    """What the game quotes on a trading day, deviation aside: from last week's close, a fifth of the way to this week's per session."""
    def close(week):
        right = bisect_left(weeks, week)
        if right == 0:
            return levels[0]
        if right == len(weeks):
            return levels[-1]
        if weeks[right] == week:
            return levels[right]
        share = (week - weeks[right - 1]) / (weeks[right] - weeks[right - 1])
        return levels[right - 1] + (levels[right] - levels[right - 1]) * share

    week = week_of(day)
    before = close(week - 1)
    return before + (close(week) - before) * (day.weekday() + 1) / 5


def build_path(market, asset):
    definition = market.assets[asset]
    engine = market.catalog["engine"]
    currency, reference = definition["currency"], definition.get("reference")
    changes = par_changes(market, asset)
    exchange = Line(exchange_nodes(market, currency)) if currency != "usd" else None
    start_day, end_day = friday(PATH_START), friday(week_of(market.coverage_end))
    unsourced = definition.get("unsourced", "flat-local")
    base_day = start_day if reference else friday(week_of(iso_date(definition["base_week"])))
    step_weeks = {last_close_before(day) + 1 for day in changes}
    # The last week in which a reference price stands still. The deviation starts after it, from zero.
    still = last_close_before(moves_from(market, asset)) if reference else None

    # The last weekly close of every block of years: a knot there keeps each stretch inside one block.
    block_years = engine["volatility_block_years"]
    block_ends = []
    for year in range(block_of(start_day, block_years) + block_years, end_day.year + 1, block_years):
        week = last_close_before(date(year, 1, 1))
        if start_day < friday(week) < end_day:
            block_ends.append(friday(week))

    def lay_out(nodes):
        """The dollar path of the nodes on the weekly grid: (points, scale, dollars, first sourced day)."""
        local = Line(nodes)
        first_local = local.nodes[0].day
        # Every day that needs a knot: published figures, par-value steps, and the start.
        days = {node.day: node for node in local.nodes if start_day <= node.day <= end_day}
        if exchange and not (unsourced == "flat-usd" and first_local > start_day):
            for node in exchange.nodes:
                if start_day <= node.day <= end_day and node.day not in days:
                    days[node.day] = None
        elif exchange:
            for node in exchange.nodes:
                if first_local <= node.day <= end_day and node.day not in days:
                    days[node.day] = None
        days.setdefault(start_day, None)
        days.setdefault(base_day, None)
        for day in block_ends if still is None else [*block_ends, friday(still)]:
            days.setdefault(day, None)

        def dollars(day):
            if exchange is None:
                return local.value(day)
            if day < first_local and unsourced == "flat-usd":
                return local.value(first_local) / exchange.value(first_local)
            return local.value(day) / exchange.value(day)

        scale = 1.0 if reference else definition["initial_points"] / dollars(base_day)
        points = []
        for day in sorted(days):
            node = days[day]
            if node is None:
                basis = "unsourced" if day < first_local else "interpolated"
                points.append((week_of(day), dollars(day) * scale, basis, False, None, None))
            else:
                points.append((week_of(day), dollars(day) * scale, node.basis, node.anchor, node.series, node.source))
        points = add_knots(points, engine["knot_tolerance"], engine["max_knot_gap_weeks"], first_local, kept)
        return points, scale, dollars, first_local, local

    # Correct the knots of the period averages until the game's own path reproduces each average.
    nodes = local_nodes(market, asset)
    kept = {}  # weeks of the knots added between figures, never dropped from pass to pass
    periods = []
    for row, value, _ in chain_observations(market, asset):
        if row.kind != "average":
            continue
        if not (row.start > start_day and row.end <= end_day):
            continue  # not wholly on the path the game runs: its knot keeps the first solution
        days = list(trading_days(row.start, row.end))
        if any(week_of(day) in step_weeks or week_of(day) + 1 in step_weeks for day in days):
            continue  # a par-value step falls in the period: its knot keeps the first solution
        periods.append((friday(week_of(middle(row.start, row.end))), days, value))
    worst_fit = 0.0
    for _ in range(FIT_PASSES if periods else 1):
        points, scale, dollars, first_local, local = lay_out(nodes)
        weeks, levels = [point[0] for point in points], [point[1] for point in points]
        ratios = {}
        for knot_day, days, value in periods:
            rate = exchange.value if exchange else (lambda day: 1.0)
            mean = sum(session_value(weeks, levels, day) * rate(day) for day in days) / len(days) / scale
            ratios[knot_day] = value / mean
        worst_fit = max((abs(ratio - 1) for ratio in ratios.values()), default=0.0)
        if worst_fit < FIT_TOLERANCE:
            break
        nodes = [node._replace(value=node.value * ratios[node.day]) if node.day in ratios and not node.fixed else node
                 for node in nodes]
    if worst_fit > 1e-6:
        raise ValueError(f"The averages of {asset} could not be fitted: worst difference {worst_fit:.2e}.")

    target = target_volatility(market, asset, exchange, changes)
    moving = points if still is None else [point for point in points if point[0] >= still]
    bridge = bridge_volatility(moving, target, step_weeks, engine["volatility_block_years"])
    years = engine["volatility_block_years"]
    sourced = [point[0] for point in points if point[3]]
    knots = []
    for week, level, basis, anchor, series, source in points:
        # Between two sourced weeks the deviation is a bridge; before the first and after the last it is free.
        bridged = sourced and sourced[0] < week <= sourced[-1]
        sigma = 0 if still is not None and week <= still else (bridge if bridged else target)[block_of(friday(week), years)]
        knots.append(Knot(week, round(level * fp.SCALE), basis, anchor, round(sigma * fp.SCALE), series, source))
    if any(knot.level <= 0 or (knot.sigma <= 0) != (still is not None and knot.week <= still) for knot in knots):
        raise ValueError(f"A knot of {asset} has no positive level or volatility.")
    if any(a.week >= b.week for a, b in zip(knots, knots[1:])):
        raise ValueError(f"Knots of {asset} are not in week order.")
    path = AssetPath(asset, definition["slot"], knots, target, bridge, step_weeks, definition["name"])
    # What the knots were made from, for the fidelity report and the tests.
    path.local, path.exchange, path.scale = local, exchange, scale
    path.dollars = lambda day: dollars(day) * scale
    path.first_sourced = first_local
    path.par_changes, path.still = changes, still
    path.fit = worst_fit
    return path


def add_knots(points, tolerance, longest, first_sourced, kept=None):
    """Add knots so a straight line stays within the tolerance of constant growth, and no stretch is too long.

    kept remembers the weeks added between each pair of points. A later call
    with slightly different levels then never drops a knot an earlier call
    added, so the fit of the averages moves smoothly from pass to pass.
    """
    result = [points[0]]
    for point in points[1:]:
        left = result[-1]
        added = fill(left, point, tolerance, longest, first_sourced)
        if kept is not None:
            weeks = kept.setdefault((left[0], point[0]), set())
            weeks.update(knot[0] for knot in added)
            if len(weeks) != len(added):
                added = [between(left, point, week, first_sourced) for week in sorted(weeks)]
        result.extend(added)
        result.append(point)
    return result


def between(left, right, week, first_sourced):
    """A knot on the line of constant growth from left to right."""
    share = (week - left[0]) / (right[0] - left[0])
    level = left[1] * (right[1] / left[1]) ** share
    basis = "unsourced" if friday(week) < first_sourced else "interpolated"
    return (week, level, basis, False, None, None)


def fill(left, right, tolerance, longest, first_sourced):
    weeks = right[0] - left[0]
    if weeks < 2:
        return []
    ratio = right[1] / left[1]
    stray = (1 + ratio) / (2 * math.sqrt(ratio)) - 1
    if stray <= tolerance and weeks <= longest:
        return []
    added = between(left, right, left[0] + weeks // 2, first_sourced)
    return [*fill(left, added, tolerance, longest, first_sourced), added,
            *fill(added, right, tolerance, longest, first_sourced)]


def bridge_volatility(points, target, step_weeks, years):
    """The weekly volatility of the campaign's deviation between sourced weeks, per block of years.

    A week's move in a campaign has two parts: the step of the straight line
    between knots, and the move of the deviation. Between two sourced weeks n
    weeks apart the deviation is a bridge, and each of its weekly moves has
    (n - 1) / n of its variance. Summed week by week over a block, the two
    parts together are set equal to the block's target, and the equation is
    solved for the deviation's volatility. Weeks of a par-value step are left
    out, as they are from the target. Outside the sourced weeks the deviation
    is free and carries the target itself.
    """
    sourced = [point[0] for point in points if point[3]]
    line, count, share = {}, {}, {}
    for left, right in zip(points, points[1:]):
        if not sourced or left[0] < sourced[0] or right[0] > sourced[-1]:
            continue
        after = bisect_left(sourced, right[0])
        apart = sourced[after] - sourced[after - 1]
        span = right[0] - left[0]
        before = left[1]
        for week in range(left[0] + 1, right[0] + 1):
            level = left[1] + (right[1] - left[1]) * (week - left[0]) / span
            if week not in step_weeks:
                block = block_of(friday(week), years)
                line[block] = line.get(block, 0.0) + math.log(level / before) ** 2
                count[block] = count.get(block, 0) + 1
                share[block] = share.get(block, 0.0) + (apart - 1) / apart
            before = level
    result = {}
    for block, sigma in target.items():
        if share.get(block, 0.0) <= 0:
            result[block] = sigma
            continue
        needed = (sigma ** 2 * count[block] - line[block]) / share[block]
        result[block] = min(2 * sigma, max(0.25 * sigma, math.sqrt(max(needed, 0.0))))
    return result
