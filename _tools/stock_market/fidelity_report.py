"""How closely the compiled market follows its sources.

  py -3.9 _tools/stock_market/fidelity_report.py [--seeds 200] [--jobs 10] [--out report.txt]

1. Sourced weeks: the level the game computes against each published closing
   figure, and the close of every campaign against the level of each sourced week.
2. Averages: the mean of the game's own daily quotes over each period, with
   record-only prices, against the published average of that period.
3. Between knots: the path against a constant-growth line through the sources.
4. Volatility: weekly changes of simulated campaigns against the target taken
   from the sources, per asset and block of years.
5. Company shares: the quote of each week with a published close against that
   close, and the range of simulated campaigns against the printed yearly ranges.
6. The falls of 1962, 1973 to 1974 and 1987 in New York.
7. Lot prices, caps and commissions as the game will apply them.

Sections 1 to 4 cover the assets with a sourced path of their own: the exchanges, IBM, gold and the
currencies (these judged from the day the market set them). A company share is its exchange's record times
a ratio and has section 5.
"""

import argparse
import math
import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta

import engine_reference as er
import fixedpoint as fp
from history_path import (
    PATH_START,
    block_of,
    chain_observations,
    close_week,
    friday,
    monday,
    moves_from,
    observed_volatility,
    session_value,
    trading_days,
    week_of,
)
from market_data import MarketData

ONE = fp.SCALE
START = date(1949, 5, 23)  # the campaign's first day; the report runs to the end of the data pack
FALLS = [("1962", date(1961, 11, 1), date(1962, 7, 31)),
         ("1973 to 1974", date(1972, 12, 1), date(1974, 12, 31)),
         ("1987", date(1987, 7, 1), date(1987, 12, 31))]


def keys(market):
    return [key for _, key in sorted((definition["slot"], key) for key, definition in market.assets.items())]


def chains(market):
    """The assets with a sourced path of their own."""
    return [key for key in keys(market) if "relative" not in market.assets[key]]


def shares(market):
    """The company shares: an exchange's record times a ratio."""
    return [key for key in keys(market) if "relative" in market.assets[key]]


def anchors(market, runs):
    lines = ["1. SOURCED WEEKS",
             "   asset                 closing figures   level against the figure (worst)   sourced weeks   campaign closes off the level"]
    first, last = week_of(START), week_of(market.coverage_end)
    worst_all, off_all = 0.0, 0
    for key in chains(market):
        path = market.path(key)
        closes, worst = 0, 0.0
        for row, value, _ in chain_observations(market, key):
            week = close_week(row)
            if row.kind != "close" or not first <= week <= last:
                continue
            # The published figure itself: in dollars at the rate of its week, on the lot's scale.
            dollars = value / path.exchange.value(friday(week)) if path.exchange else value
            worst = max(worst, abs(path.level(week) / ONE / (dollars * path.scale) - 1))
            closes += 1
        weeks = {knot.week: er.round_price(knot.level) for knot in path.knots if knot.anchor and first <= knot.week <= last}
        off = sum(1 for records in runs for record in records
                  if record.slot == path.slot and record.week in weeks and record.close != weeks[record.week])
        worst_all, off_all = max(worst_all, worst), off_all + off
        lines.append(f"   {key:<22}{closes:>15}   {worst:>32.2e}   {len(weeks):>13}   {off:>29}")
    lines.append(f"   Worst level error {worst_all:.2e} (the fifth decimal of a level); {off_all} closes off in {len(runs)} campaigns.")
    lines.append("   A sourced week is the week of a closing figure or the week that carries a period average (section 2).")
    return lines, worst_all < 1e-6 and off_all == 0


def averages(market):
    lines = ["2. PUBLISHED AVERAGES",
             "   asset                 averages   mean of the game's daily quotes against each: worst   mean          left out"]
    worst_all = 0.0
    for key in chains(market):
        path = market.path(key)
        weeks, levels = path.weeks, [knot.level / ONE for knot in path.knots]
        first_day, last_day = friday(weeks[0]), friday(weeks[-1])
        errors, left_out = [], 0
        for row, value, _ in chain_observations(market, key):
            if row.kind != "average" or row.end < START or row.start > market.coverage_end:
                continue
            days = list(trading_days(row.start, row.end))
            if any(week_of(day) + 1 in path.excluded_weeks or week_of(day) in path.excluded_weeks for day in days) \
                    or not (row.start > first_day and row.end <= last_day):
                left_out += 1  # a par-value step falls in the period, or the period reaches past the path
                continue
            rate = path.exchange.value if path.exchange else (lambda day: 1.0)
            mean = sum(session_value(weeks, levels, day) * rate(day) for day in days) / len(days) / path.scale
            errors.append(abs(mean / value - 1))
        if errors:
            worst_all = max(worst_all, max(errors))
            lines.append(f"   {key:<22}{len(errors):>8}   {max(errors):>52.2e}   {sum(errors) / len(errors):.2e}   {left_out:>10}")
        else:
            lines.append(f"   {key:<22}{0:>8}   (closing figures only){'':>32}{left_out:>21}")
    lines.append("   Daily quotes with record-only prices: from last week's close, a fifth of the way to this week's per session.")
    lines.append("   Left out: periods with a par-value step of the currency, where the week's knots are set by the step.")
    return lines, worst_all


def between(market):
    lines = ["3. BETWEEN KNOTS", "   asset                 knots   sourced   weeks   worst distance from the constant-growth line"]
    for key in chains(market):
        path = market.path(key)
        worst = 0.0
        for left, right in zip(path.knots, path.knots[1:]):
            if right.week in path.excluded_weeks or right.week - left.week < 2:
                continue
            for week in range(left.week + 1, right.week):
                share = (week - left.week) / (right.week - left.week)
                growth = left.level * (right.level / left.level) ** share
                worst = max(worst, abs(path.level(week) / growth - 1))
        lines.append(f"   {key:<22}{len(path.knots):>5}   {len(path.anchors):>7}   {path.knots[-1].week - path.knots[0].week:>5}   {worst:.3%}")
    return lines


def volatility(market, runs):
    years = market.catalog["engine"]["volatility_block_years"]
    lines = ["4. WEEKLY VOLATILITY (standard deviation of weekly log changes)",
             f"   {len(runs)} campaigns. Target: from the changes between published figures inside the campaign, per block of {years} years.",
             "   asset                 block   target   campaigns   ratio   deviation's own   target from"]
    worst, total, inside = 0.0, 0, 0
    for key in chains(market):
        path = market.path(key)
        definition = market.assets[key]
        # A reference price stands still while it is official: only the weeks after that are judged.
        moving = PATH_START if path.still is None else path.still + 1
        start = START if path.still is None else moves_from(market, key)
        window = observed_volatility(market, key, path.exchange, path.par_changes, start, market.coverage_end)
        floor = market.catalog["engine"]["minimum_weekly_volatility"]
        sums = {}
        for records in runs:
            previous = None
            for record in records:
                if record.slot != path.slot:
                    continue
                if previous is not None and record.week not in path.excluded_weeks and record.week > moving:
                    block = block_of(friday(record.week), years)
                    cell = sums.setdefault(block, [0.0, 0])
                    cell[0] += math.log(record.close / previous.close) ** 2
                    cell[1] += 1
                previous = record
        for block in sorted(sums):
            if block not in path.target_volatility or sums[block][1] < 26 * len(runs):
                continue
            realised = math.sqrt(sums[block][0] / sums[block][1])
            own = block in window and window[block][1] >= 8
            target = max(floor, definition["volatility_scale"] * window[block][0]) if own else path.target_volatility[block]
            ratio = realised / target
            total += 1
            inside += abs(ratio - 1) <= 0.10
            worst = max(worst, abs(ratio - 1))
            note = f"{window[block][1]} changes" if own else "the nearest block with figures"
            lines.append(f"   {key:<22}{block:>5}   {target:>6.4f}   {realised:>9.4f}   {ratio:>5.2f}   "
                         f"{path.bridge_volatility[block]:>15.4f}   {note}")
    lines.append(f"   {inside} of {total} blocks within 10 percent of target; worst {worst:.1%}.")
    return lines, inside == total


def company_shares(market, runs):
    years = market.catalog["engine"]["volatility_block_years"]
    lines = ["5. COMPANY SHARES (the exchange's record times a ratio with a knot at each published close)",
             ("   asset                 exchange       closes   quoted to the thousandth   worst level error   "
              "campaign closes off at a close   knots")]
    blocks = [f"   Yearly range, ln(highest / lowest sale), against the weekly closes of {len(runs)} campaigns over the same weeks:",
              "   asset                 block   ranges   printed   campaigns   ratio   deviation's own   volatility from"]
    exact = True
    for key in shares(market):
        path = market.path(key)
        base = market.assets[key]["relative"]["base"]
        quoted = sum(1 for week, close in path.closes.items() if er.round_price(path.level(week)) == er.round_price(close))
        worst = max(abs(path.level(week) / close - 1) for week, close in path.closes.items())
        closes = [{record.week: record.close for record in records if record.slot == path.slot} for records in runs]
        off = sum(1 for run in closes for week in path.closes
                  if week in run and run[week] != er.round_price(path.level(week)))
        exact = exact and quoted == len(path.closes) and off == 0
        lines.append(f"   {key:<22}{base:<15}{len(path.closes):>6}   {quoted:>24}   {worst:>17.2e}   {off:>30}   {len(path.knots):>5}")
        sums = {}
        for row in market.share_ranges[key]:
            start, end = week_of(row.start), week_of(row.end)
            if start - 1 < PATH_START:
                continue
            cell = sums.setdefault(block_of(date(row.year, 7, 1), years), [0, 0.0, 0.0, 0])
            cell[0] += 1
            cell[1] += math.log(float(row.high) / float(row.low))
            for run in closes:
                if start - 1 not in run or end not in run:
                    continue  # the share was not yet listed, or the campaign had not begun
                span = [run[week] for week in range(start - 1, end + 1)]
                cell[2] += math.log(max(span) / min(span))
                cell[3] += 1
        for block in sorted(sums):
            count, printed, simulated, sample = sums[block]
            if block in path.solved:
                note = f"{count} ranges"
            else:
                nearest = min(path.solved, key=lambda known: (abs(known - block), known))
                note = f"the block of {nearest} (fewer than three ranges)"
            campaigns = f"{simulated / sample:>9.3f}   {simulated / sample / (printed / count):>5.2f}" if sample else f"{'':>9}   {'':>5}"
            blocks.append(f"   {key:<22}{block:>5}   {count:>6}   {printed / count:>7.3f}   {campaigns}   "
                          f"{path.bridge_volatility[block]:>15.4f}   {note}")
    lines.append("   A close is quoted at the published figure after the company's later splits, on the share's scale.")
    lines.extend(blocks)
    lines.append("   The printed range is of every sale of the year; a campaign's is of 52 weekly closes, which reach a little less far.")
    return lines, exact


def peak_to_trough(levels, first):
    best, peak, peak_week = 0.0, levels[0], first
    top = low = (first, levels[0])
    for offset, level in enumerate(levels):
        if level > peak:
            peak, peak_week = level, first + offset
        if level / peak - 1 < best:
            best = level / peak - 1
            top, low = (peak_week, peak), (first + offset, level)
    return best, top, low


def percentile(ordered, share):
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def falls(market, runs):
    path = market.path("nyse-basket")
    lines = ["6. NEW YORK: THE THREE FALLS (peak to trough of weekly closes inside the window)",
             "   fall            record: peak        trough       change    campaigns: median   5th to 95th percentile"]
    for name, start, end in FALLS:
        first, last = week_of(start), week_of(end)

        record, top, low = peak_to_trough([path.level(week) for week in range(first, last + 1)], first)
        campaign = sorted(
            peak_to_trough([row.close for row in records if row.slot == path.slot and first <= row.week <= last], first)[0]
            for records in runs
        )
        median, lower, upper = (percentile(campaign, share) for share in (0.5, 0.05, 0.95))
        lines.append(f"   {name:<14}  {monday(top[0]) + timedelta(days=4)}  {monday(low[0]) + timedelta(days=4)}  {record:>8.1%}"
                     f"   {median:>17.1%}   {lower:.1%} to {upper:.1%}")
    return lines


def terms(market):
    lines = ["7. LOTS, CAPS AND COMMISSIONS",
             "   asset                 quote points: 1949     highest (year)        lots all governments may hold"]
    for key in keys(market):
        path = market.path(key)
        weeks = range(week_of(START), week_of(market.coverage_end) + 1)
        levels = [(path.level(week), week) for week in weeks
                  if market.listings(monday(week), key) or market.listings(monday(week) + timedelta(days=4), key)]
        top, week = max(levels)
        cap = er.float_lots(market, key)
        opening = f"{path.level(week_of(START)) / ONE:.3f}" if market.listings(START, key) else "unlisted"
        lines.append(f"   {key:<22}{opening:>26}   {top / ONE:>12.3f} ({monday(week).year})   "
                     f"{cap if cap is not None else 'no sourced market value: no cap':>10}")
    lines.append("   Treasury conversion and the nominal USD cost of one New York lot:")
    for year in (1949, 1980, 1989):
        week = week_of(date(year, 5, 23) if year == 1949 else date(year, 1, 1))
        k = market.conversion().level(week)
        quote = market.path("nyse-basket").level(week)
        nominal = next(r.value for r in market.observations["bea-gdp-nominal"] if r.end.year == year)
        lines.append(f"   {year}: k={k / ONE:.5f}, lot={quote / ONE / 100:.3f} million USD, "
                     f"treasury debit before fees={er.unit_price(quote, k) / ONE / 1000:.5f}; "
                     f"US nominal GDP={nominal} billion USD.")
    # Compare the 1949 start target and the first 1980 monthly observation with BEA nominal GDP.
    for year, game_gdp, evidence in [(1949, 6547.479, "opening GDP target in CWIC_Start_Productivity_Generated"),
                                     (1980, 19832.226, "first monthly USA CWIC_ECON observation, 1 Feb 1980")]:
        nominal = next(r.value for r in market.observations["bea-gdp-nominal"] if r.end.year == year)
        lines.append(f"   {year} USA cross-check: {game_gdp} / {nominal} = {game_gdp / float(nominal):.3f} "
                     f"treasury units per nominal billion ({evidence}).")
    for venue, definition in market.catalog["venues"].items():
        steps = ", ".join(f"buy {fee['buy_percent']}% / sell {fee['sell_percent']}% from {fee['from']} ({fee['status']})" for fee in definition["fees"])
        lines.append(f"   {venue}: {steps or 'no exchange, no charge'}")
    return lines


Close = namedtuple("Close", "slot week close")
SHARED = {}


def campaign(seed):
    """The weekly closes of one campaign, as plain numbers: they travel between processes."""
    if "market" not in SHARED:
        SHARED["market"] = MarketData()
    market = SHARED["market"]
    records = er.Engine(market, fixed_seed=seed * 97).run_weeks(START, market.coverage_end)
    return [(record.slot, record.week, record.close) for record in records]


def report(market, seeds, jobs=10):
    with ProcessPoolExecutor(min(jobs, seeds)) as pool:
        runs = [[Close(*row) for row in rows] for rows in pool.map(campaign, range(1, seeds + 1))]
    one, anchors_ok = anchors(market, runs)
    two, worst_average = averages(market)
    four, volatility_ok = volatility(market, runs)
    five, shares_ok = company_shares(market, runs)
    lines = [(f"CWIC market fidelity report: pack {market.catalog['version']}, {seeds} simulated campaigns, "
             f"{START} to {market.coverage_end}."), ""]
    for section in (one, two, between(market), four, five, falls(market, runs), terms(market)):
        lines.extend(section + [""])
    lines.append("RESULT")
    averages_ok = worst_average < 1e-6
    lines.append(f"   Published closing figures and sourced weeks reproduced exactly: {'yes' if anchors_ok else 'NO'}.")
    lines.append(f"   Published averages reproduced by the daily quotes: {'yes' if averages_ok else 'NO'} "
                 f"(worst difference {worst_average:.2e}).")
    lines.append(f"   Volatility within 10 percent of target in every block: {'yes' if volatility_ok else 'NO'}.")
    lines.append(f"   Company shares quoted at every published close, in the record and in every campaign: {'yes' if shares_ok else 'NO'}.")
    return lines, anchors_ok and averages_ok and volatility_ok and shares_ok


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, default=200)
    parser.add_argument("--jobs", type=int, default=10, help="campaigns simulated side by side")
    parser.add_argument("--out")
    args = parser.parse_args()
    lines, passed = report(MarketData(), args.seeds, args.jobs)
    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    sys.stdout.write(text)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
