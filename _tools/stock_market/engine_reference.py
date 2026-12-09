"""The price engine exactly as the game scripts run it, in the game's own arithmetic.

Every step below has a twin in Cold War Iron Curtain/common/scripted_effects/
CWIC_Stock_Market_*.txt, with the same operations in the same order, so a
campaign replayed here from its logged seeds gives the same numbers as the
game to the last decimal. The in-game fixture compares the two.

All values are counts of 0.00001 (see fixedpoint.py).

Weekly close = H x Dp x (1 + dt) x (1 + e), rounded to thousandths:
  H   the historical level, a straight line between two knots;
  e   the campaign's own deviation, a bridge that is pulled to zero at each
      anchor: e = e - e/r + sigma x z x c(r) x (1 + e), r weeks to the anchor;
  Dp  a lasting alternate-history factor (1 on the historical course);
  dt  a passing one, multiplied by 0.96 every week.
"""

from collections import namedtuple
from datetime import date, timedelta
from statistics import NormalDist

import fixedpoint as fp
from history_path import EPOCH_GAME_DAY, game_day, level_in_segment, week_of
from market_data import iso_date


ONE = fp.SCALE
THOUSAND = 1000 * fp.SCALE
SESSIONS = 5
DAILY_SHARE = fp.raw("0.44721")  # one fifth of a week's variance per session: 1 / sqrt(5)
DEVIATION_LIMITS = (fp.raw("-0.9"), fp.raw("9"))
PERSISTENT_LIMITS = (fp.raw("0.05"), fp.raw("20"))
INTRAWEEK_LIMITS = (fp.raw("-0.5"), fp.raw("0.5"))
SMALLEST_PRICE = fp.raw("0.001")
LARGEST_PRICE = fp.raw("600000")  # keeps price x 1.5 x 1000 inside the 64-bit product
LARGEST_ORDER = 1000  # lots in one order
LARGEST_GROSS = fp.raw("9000000")  # above any country's cap; keeps the fee product in range

Record = namedtuple("Record", "week day slot close level deviation transient persistent rng_a rng_b change")
Fill = namedtuple("Fill", "result lots price fee whole carry shortfall")

SHOCK_ORDER = ["default", "capitulation", "world_war"]  # the order cwic_stock_campaign_shocks tests them
BOUGHT, NO_CASH, IN_DEFAULT, VENUE_SHUT, NO_LOTS, SOLD, OVER_GDP_CAP, OVER_ASSET_CAP = range(1, 9)


def generator(definition):
    modulus, multiplier = definition["modulus"], definition["multiplier"]
    quotient, remainder = divmod(modulus, multiplier)
    if remainder >= quotient:
        raise ValueError("Schrage's method needs modulus mod multiplier below modulus div multiplier.")
    return modulus, multiplier, quotient, remainder


def advance(state, modulus, multiplier, quotient, remainder):
    """One Lehmer step by Schrage's method: no intermediate above two million."""
    low = fp.mod(state, quotient * ONE)
    high = fp.divide(fp.subtract(state, low), quotient * ONE)
    state = fp.subtract(fp.multiply(low, multiplier * ONE), fp.multiply(high, remainder * ONE))
    if state < 0:
        state = fp.add(state, modulus * ONE)
    return state


def normal_table(size):
    """Standard normal values at the middle of each of `size` equal slices, scaled to variance one."""
    values = [NormalDist().inv_cdf((index + 0.5) / size) for index in range(size)]
    spread = (sum(value * value for value in values) / size) ** 0.5
    return [round(value / spread * ONE) for value in values]


def bridge_table(weeks):
    """c(r) = sqrt((r - 1) / r) for r weeks to the anchor; entry 0 is unused."""
    return [0] + [round(((r - 1) / r) ** 0.5 * ONE) for r in range(1, weeks + 1)]


def round_price(value):
    """To thousandths (thousands of dollars per lot), between 0.001 and the ceiling."""
    value = fp.at_most(value, LARGEST_PRICE)
    return fp.at_least(fp.divide(fp.round_whole(fp.multiply(value, THOUSAND)), THOUSAND), SMALLEST_PRICE)


def fixed_seeds(seed, slot):
    """The seeds the fixture asks for with global.cwic_stock_fixed_seed."""
    return ((seed + slot * 1009 + 1) * ONE, (seed * 2 + slot * 2003 + 3) * ONE, (seed + slot * 3001 + 5) * ONE)


def game_days(start, end):
    """The days the game steps through: the Gregorian calendar without 29 February."""
    day = start
    while day <= end:
        if (day.month, day.day) != (2, 29):
            yield day
        day += timedelta(days=1)


class Asset:
    def __init__(self, path, listed_from, host):
        self.path, self.slot, self.listed_from, self.host = path, path.slot, listed_from, host
        self.quote = self.prior_close = self.open_quote = self.target_close = 0
        self.rng_a = self.rng_b = self.rng_d = 0
        self.deviation = self.transient = self.intraweek = self.level = 0
        self.persistent = ONE
        self.segment = None


class Engine:
    def __init__(self, market, fixed_seed=None, seeds=None, wiggle=True, shocks=None):
        engine = market.catalog["engine"]
        self.market = market
        self.gen_a = generator(engine["generators"]["weekly_a"])
        self.gen_b = generator(engine["generators"]["weekly_b"])
        self.gen_d = generator(engine["generators"]["daily"])
        self.normal = normal_table(engine["normal_table_size"])
        self.bridge = bridge_table(engine["bridge_table_weeks"])
        self.longest = engine["bridge_table_weeks"]
        self.decay = fp.raw(str(engine["transient_decay"]))
        self.shock_table = engine["shocks"]
        self.fixed_seed, self.seeds, self.wiggle = fixed_seed, seeds or {}, wiggle
        self.shocks = shocks or {}  # {(week, slot): [shock names]}; slot None is every asset
        self.assets = []
        for key, definition in sorted(market.assets.items(), key=lambda pair: pair[1]["slot"]):
            listing = next(row for row in market.catalog["listings"] if row["asset"] == key)
            host = market.catalog["venues"][listing["venue"]]["host"]
            self.assets.append(Asset(market.path(key), game_day(iso_date(listing["from"])), host))
        self.week_active = False
        self.day = self.weekday = self.week = None
        self.last_session_day = None
        self.records = []
        self.sessions = []  # (day, slot, quote) for every trading session

    # --- cwic_stock_run_day -------------------------------------------------
    def run_day(self, day):
        self.day, self.weekday = game_day(day), day.weekday()
        self.week = (self.day - self.weekday - EPOCH_GAME_DAY) // 7
        for asset in self.assets:
            if asset.quote == 0 and self.day >= asset.listed_from:
                self.open_listing(asset)
        self.market_day()

    def run(self, start, end):
        for day in game_days(start, end):
            self.run_day(day)
        return self.records

    def run_weeks(self, start, end):
        """Weekly closes only, from the Monday of start to the week of end. The closes are the same
        as those of run(): the sessions have a random state of their own."""
        for week in range(week_of(start), week_of(end) + 1):
            self.week, self.weekday = week, 0
            self.day = EPOCH_GAME_DAY + 7 * week
            for asset in self.assets:
                if asset.quote == 0 and self.day + 4 >= asset.listed_from:
                    self.open_listing(asset)
                if asset.quote > 0:
                    self.week_step(asset)
                    asset.quote = asset.target_close
                    self.last_session_day = self.day + 4
                    self.archive(asset)
        return self.records

    # --- cwic_stock_open_listing ----------------------------------------------
    def open_listing(self, asset):
        self.seed(asset)
        asset.persistent, asset.transient, asset.deviation, asset.intraweek = ONE, 0, 0, 0
        asset.segment = None
        # The last close before today: this week's on a weekend, last week's otherwise.
        asset.level = self.read_level(asset, self.week if self.weekday > 4 else self.week - 1)
        asset.quote = asset.target_close = round_price(asset.level)
        asset.prior_close = asset.open_quote = asset.quote

    # --- cwic_stock_migrate (one asset of an older campaign) ------------------
    def migrate(self, asset, old_quote, old_open=0, old_target=0):
        """Carry a quote of the first engine over: its distance from history becomes the passing factor."""
        self.seed(asset)
        asset.persistent, asset.deviation, asset.intraweek = ONE, 0, 0
        asset.segment = None
        asset.level = self.read_level(asset, self.week if self.weekday > 4 else self.week - 1)
        asset.quote = old_quote
        asset.transient = fp.clamp(fp.subtract(fp.divide(old_quote, asset.level), ONE), *DEVIATION_LIMITS)
        asset.open_quote, asset.target_close = old_open, old_target
        if old_target == 0:
            asset.open_quote = asset.target_close = old_quote

    def seed(self, asset):
        if asset.slot in self.seeds:
            asset.rng_a, asset.rng_b, asset.rng_d = self.seeds[asset.slot]
        elif self.fixed_seed is not None:
            asset.rng_a, asset.rng_b, asset.rng_d = fixed_seeds(self.fixed_seed, asset.slot)
        else:
            raise ValueError("The reference needs the campaign's logged seeds or a fixed seed.")

    # --- cwic_stock_read_level ------------------------------------------------
    def read_level(self, asset, week):
        if asset.segment is None or asset.segment.week1 < week:
            asset.segment = asset.path.segment(week)
        return level_in_segment(asset.segment, week)

    # --- cwic_stock_market_day ------------------------------------------------
    def market_day(self):
        if self.weekday < SESSIONS:
            new_week = not self.week_active
            self.week_active = True
            for asset in self.assets:
                if asset.quote > 0:
                    if new_week:
                        self.week_step(asset)
                    self.session(asset)
            self.last_session_day = self.day
        elif self.week_active:
            self.week_active = False
            for asset in self.assets:
                if asset.quote > 0:
                    asset.quote = asset.target_close  # a week cut short by 29 February still closes
                    self.archive(asset)

    # --- cwic_stock_week_step -------------------------------------------------
    def week_step(self, asset):
        asset.prior_close = asset.open_quote = asset.quote
        asset.intraweek = 0
        asset.level = self.read_level(asset, self.week)
        z = self.draw_weekly(asset)
        r = self.longest
        if asset.segment.anchor >= self.week:
            r = min(asset.segment.anchor - self.week + 1, self.longest)
        if self.wiggle:
            pull = fp.divide(asset.deviation, r * ONE)
            push = fp.multiply(fp.multiply(asset.segment.sigma, z), self.bridge[r])
            # A share of the price, not of the record: the week's change in percent is the same at any distance.
            push = fp.multiply(push, fp.add(asset.deviation, ONE))
            asset.deviation = fp.clamp(fp.add(fp.subtract(asset.deviation, pull), push), *DEVIATION_LIMITS)
        else:
            asset.deviation = 0
        asset.transient = fp.multiply(asset.transient, self.decay)
        struck = self.shocks.get((self.week, None), []) + self.shocks.get((self.week, asset.slot), [])
        for name in sorted(struck, key=SHOCK_ORDER.index):
            shock = self.shock_table[name]
            asset.persistent = fp.multiply(asset.persistent, fp.raw(str(shock["persistent"])))
            asset.transient = fp.add(asset.transient, fp.raw(str(shock["transient"])))
        asset.persistent = fp.clamp(asset.persistent, *PERSISTENT_LIMITS)
        asset.transient = fp.clamp(asset.transient, *DEVIATION_LIMITS)
        close = fp.multiply(asset.level, asset.persistent)
        close = fp.multiply(close, fp.add(asset.transient, ONE))
        close = fp.multiply(close, fp.add(asset.deviation, ONE))
        asset.target_close = round_price(close)

    def draw_weekly(self, asset):
        asset.rng_a = advance(asset.rng_a, *self.gen_a)
        asset.rng_b = advance(asset.rng_b, *self.gen_b)
        combined = fp.subtract(asset.rng_a, asset.rng_b)
        if combined < ONE:
            combined = fp.add(combined, (self.gen_a[0] - 1) * ONE)
        return self.normal[fp.mod(combined, len(self.normal) * ONE) // ONE]

    # --- cwic_stock_quote_session ---------------------------------------------
    def session(self, asset):
        asset.rng_d = advance(asset.rng_d, *self.gen_d)
        z = self.normal[fp.mod(asset.rng_d, len(self.normal) * ONE) // ONE]
        step = self.weekday + 1
        r = SESSIONS + 1 - step
        if self.wiggle:
            pull = fp.divide(asset.intraweek, r * ONE)
            push = fp.multiply(fp.multiply(fp.multiply(asset.segment.sigma, DAILY_SHARE), z), self.bridge[r])
            asset.intraweek = fp.clamp(fp.add(fp.subtract(asset.intraweek, pull), push), *INTRAWEEK_LIMITS)
        else:
            asset.intraweek = 0
        line = fp.subtract(asset.target_close, asset.open_quote)
        line = fp.divide(fp.multiply(line, step * ONE), SESSIONS * ONE)
        line = fp.add(line, asset.open_quote)
        asset.quote = round_price(fp.multiply(line, fp.add(asset.intraweek, ONE)))
        self.sessions.append((self.day, asset.slot, asset.quote))

    # --- cwic_stock_archive_week (the logged line) ----------------------------
    def archive(self, asset):
        change = 0
        if asset.prior_close > 0:
            change = fp.divide(fp.multiply(fp.subtract(asset.quote, asset.prior_close), 100 * ONE), asset.prior_close)
        self.records.append(Record(self.week, self.last_session_day, asset.slot, asset.quote, asset.level,
                                   asset.deviation, asset.transient, asset.persistent,
                                   asset.rng_a, asset.rng_b, change))


def log_line(record):
    """The CWIC_MKT line the game writes for one asset at the weekend."""
    return ";".join(["CWIC_MKT", fp.show(record.week * ONE, 0), fp.show(record.day * ONE, 0), str(record.slot),
                     fp.show(record.close, 3), fp.show(record.level, 5), fp.show(record.deviation, 5),
                     fp.show(record.transient, 5), fp.show(record.persistent, 5),
                     fp.show(record.rng_a, 0), fp.show(record.rng_b, 0)])


# --- Orders: cwic_stock_execute_order ------------------------------------------

def fee_rate(market, asset, day):
    """The venue's commission as a fraction, on a game day."""
    listing = next(row for row in market.catalog["listings"] if row["asset"] == asset)
    rate = None
    for fee in market.catalog["venues"][listing["venue"]]["fees"]:
        if game_day(iso_date(fee["from"])) <= day:
            rate = fee["percent"]
    return fp.raw(f"{rate / 100:.5f}")


def float_lots(market, asset):
    """Lots that all holders together may own: the capped share of the sourced market value."""
    value = market.assets[asset].get("market_value")
    if value is None:
        return None
    level = market.path(asset).level(week_of(iso_date(value["date"]))) / ONE
    return max(1, int(market.catalog["engine"]["caps"]["asset_share"] * value["usd_billions"] * 1000 / level))


def gdp_limit_factor(market):
    """Millions of holdings allowed per billion of GDP."""
    return fp.raw(f"{market.catalog['engine']['caps']['gdp_share'] * 1000:.5f}")


def fill_order(price, lots, rate, carry, cash_billions):
    """Settle a signed number of lots at a price. Cash moves in whole millions; the rest is carried.

    carry is what the country has already paid beyond its costs (0 to 0.999 million).
    Returns the result code, the fee, the whole millions posted (negative for a
    purchase), the new carry and any shortfall. The caps and the venue are
    checked by the caller.
    """
    count = abs(lots) * ONE
    gross = fp.multiply(price, count)
    fee = fp.divide(fp.round_whole(fp.multiply(fp.multiply(gross, rate), THOUSAND)), THOUSAND)
    if lots > 0:
        need = fp.subtract(fp.add(gross, fee), carry)
        if need <= 0:
            return Fill(1, lots, price, fee, 0, -need, 0)
        part = fp.mod(need, ONE)
        whole = fp.subtract(need, part)
        if part > 0:
            whole = fp.add(whole, ONE)
        if fp.divide(whole, THOUSAND) > cash_billions or cash_billions <= 0:
            shortfall = fp.subtract(whole, fp.multiply(fp.at_least(cash_billions, 0), THOUSAND))
            return Fill(2, 0, price, fee, 0, carry, shortfall)
        return Fill(1, lots, price, fee, -whole, fp.subtract(whole, need), 0)
    total = fp.add(fp.subtract(gross, fee), carry)
    part = fp.mod(total, ONE)
    return Fill(6, lots, price, fee, fp.subtract(total, part), part, 0)


class Portfolio:
    """One country's holdings, settled as cwic_stock_execute_order settles them."""

    def __init__(self, cash_billions, slots):
        self.cash = cash_billions
        self.lots, self.cost = [0] * slots, [0] * slots
        self.carry = self.cost_total = self.realised = self.fees = 0

    def order(self, slot, lots, price, rate, gdp_limit=None, float_lots=None, lots_out=0,
              venue_open=True, in_default=False):
        """Returns (result code, Fill or None). gdp_limit is in millions; None means no cap applies."""
        count = min(abs(lots), LARGEST_ORDER)
        lots = count if lots > 0 else -count
        if price <= 0 or not venue_open:
            return VENUE_SHUT, None
        if lots > 0 and in_default:
            return IN_DEFAULT, None
        if lots < 0 and self.lots[slot] < count:
            return NO_LOTS, None
        gross = fp.multiply(price, count * ONE)
        if lots > 0:
            if gross > LARGEST_GROSS:
                return OVER_GDP_CAP, None
            fill = fill_order(price, lots, rate, self.carry, self.cash)
            cost = fp.add(gross, fill.fee)
            if gdp_limit is not None and fp.add(self.cost_total, cost) > gdp_limit:
                return OVER_GDP_CAP, None
            if float_lots is not None and lots_out + count > float_lots:
                return OVER_ASSET_CAP, None
            if fill.result == NO_CASH:
                return NO_CASH, fill
            self.cash = fp.add(self.cash, fp.divide(fill.whole, THOUSAND))
            self.carry = fill.carry
            self.lots[slot] += count
            self.cost[slot] = fp.add(self.cost[slot], cost)
            self.cost_total = fp.add(self.cost_total, cost)
            self.fees = fp.add(self.fees, fill.fee)
            return BOUGHT, fill
        fill = fill_order(price, lots, rate, self.carry, self.cash)
        basis = self.cost[slot]
        if count < self.lots[slot]:
            basis = fp.divide(fp.multiply(self.cost[slot], count * ONE), self.lots[slot] * ONE)
        self.cash = fp.add(self.cash, fp.divide(fill.whole, THOUSAND))
        self.carry = fill.carry
        self.lots[slot] -= count
        self.cost[slot] = fp.subtract(self.cost[slot], basis)
        self.cost_total = fp.subtract(self.cost_total, basis)
        self.realised = fp.add(self.realised, fp.subtract(fp.subtract(gross, fill.fee), basis))
        self.fees = fp.add(self.fees, fill.fee)
        return SOLD, fill


def replay(market, fixed_seed=1, start=None, end=None, **options):
    engine = Engine(market, fixed_seed=fixed_seed, **options)
    engine.run(start or date(1949, 5, 23), end or market.coverage_end)
    return engine
