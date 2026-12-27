"""The price engine exactly as the game scripts run it, in the game's own arithmetic.

Every step below has a twin in Cold War Iron Curtain/common/scripted_effects/
CWIC_Stock_Market_*.txt, with the same operations in the same order, so a
campaign replayed here from its logged seeds gives the same numbers as the
game to the last decimal. The in-game fixture compares the two.

All values are counts of 0.00001 (see fixedpoint.py).

Weekly close = H x Dp x (1 + dt) x (1 + g) x (1 + e), rounded to thousandths:
  H   the historical level, a straight line between two knots; for a company share
      the level of its exchange's basket times a ratio that is such a line (relative_path.py);
  g   the host's growth against the record (links.py): zero while the campaign's
      economy keeps the pace it has shown, and zero with e under the rule
      that holds prices to the record;
  e   the campaign's own deviation, a bridge that is pulled to zero at each
      anchor: e = e - e/r + sigma x z x c(r) x (1 + e), r weeks to the anchor;
  Dp  a lasting alternate-history factor (1 on the historical course);
  dt  a passing one, multiplied by 0.96 every week.

Money. A quote is in points; one lot is 10,000 dollars of the day a point. The
treasury of the game is not in those dollars: it pays k thousandths of a treasury
unit for a million dollars, where k (treasury units per billion dollars) follows
a sourced price level week by week (history_path.conversion_path). Only a state
fund deals in shares (_tools/stock_market/state_reference.py): it buys from and sells
into its own cash. Its books are kept in thousandths of a treasury unit.
"""

from collections import namedtuple
from datetime import date, timedelta
from statistics import NormalDist
from types import SimpleNamespace

import fixedpoint as fp
import links
from history_path import EPOCH_GAME_DAY, game_day, level_in_segment, week_of
from issuers import issuers, venture
from market_data import iso_date
from relative_path import level_from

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
LARGEST_GROSS = fp.raw("9000000")  # 9,000 treasury units: above any country's cap; keeps the fee product in range
LARGEST_K = fp.raw("30")  # treasury units per billion dollars; with the largest price it keeps a lot's price in range
LARGEST_RATE = fp.raw("0.1")  # a commission as a fraction
LOT_DIVISOR = 100 * fp.SCALE  # a quote of 100 points is a lot of one million dollars
ENGINE = 5  # global.cwic_stock_engine once a campaign is on these rules

Record = namedtuple("Record", "week day slot close level deviation transient persistent rng_a rng_b change")
# unit: the price of one lot. cash: what the fund's cash changes by. All in thousandths of a treasury unit.
Fill = namedtuple("Fill", "result lots unit gross fee cash")

SHOCK_ORDER = ["default", "capitulation", "world_war"]  # the order cwic_stock_campaign_shocks tests them
(BOUGHT, NO_CASH, IN_DEFAULT, VENUE_SHUT, NO_LOTS, SOLD, OVER_GDP_CAP, OVER_ASSET_CAP, TOO_LARGE) = range(1, 10)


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
    """To thousandths of a point, between 0.001 and the ceiling."""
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
    def __init__(self, path, listed_from, host, base=None, listed_until=None, paid=True):
        self.path, self.slot, self.listed_from, self.host = path, path.slot, listed_from, host
        # The first day the share is no longer listed (None: it stays), and whether its holders are paid then.
        self.listed_until, self.paid = listed_until, paid
        self.base = base  # a company share: the asset whose level its ratio multiplies
        self.quote = self.prior_close = self.open_quote = self.target_close = 0
        self.rng_a = self.rng_b = self.rng_d = 0
        self.deviation = self.transient = self.intraweek = self.level = self.growth = 0
        self.persistent = ONE
        self.next_add, self.next_mult = 0, ONE
        self.segment = None

    def listed(self, day):
        return self.listed_from <= day and (self.listed_until is None or day < self.listed_until)


class Engine:
    def __init__(self, market, fixed_seed=None, seeds=None, wiggle=True, shocks=None, with_issuers=False):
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
        self.swing = {}  # {host: a factor on the size of its listings' own moves}: cwic_st_swing, a rule of the host's
        # assets: with issuers, one for each slot, in slot order. Without them, the securities with a record only.
        # listing_order is the order of the game's list: those securities first, then the issuers.
        self.assets, self.by_slot = [], {}
        for key, definition in sorted(market.assets.items(), key=lambda pair: pair[1]["slot"]):
            listing = next(row for row in market.catalog["listings"] if row["asset"] == key)
            host = market.host(key)  # None for gold and the currencies
            base = definition.get("relative", {}).get("base")
            asset = Asset(market.path(key), game_day(iso_date(listing["from"])), host,
                          None if base is None else self.by_slot[market.assets[base]["slot"]],
                          game_day(iso_date(listing["until"])) if "until" in listing else None,
                          listing.get("ending", {}).get("paid", True))
            self.assets.append(asset)
            self.by_slot[asset.slot] = asset
        self.listing_order = list(self.assets)
        self.endings = []  # (week, slot, last price, whether the holders are paid): the CWIC_MKT_END lines
        # The economy's side (CWIC_Stock_Market_Links.txt). economy holds what a campaign shows of each host:
        # {host: {"year_index": the economy's count of yearly rolls, "growth": its yearly figure as a count,
        # "conditions": see links.HostLinks.week}}; world holds the conditions that belong to no host.
        self.issuer_slots = {}
        self.backed = set()
        if with_issuers:
            for x in issuers():
                slot = x["slot"]
                base = self.by_slot[x["base"]]
                first = 0 if x["before_start"] else game_day(iso_date(x["first"])) if x["first"] else 9999999
                asset = Asset(SimpleNamespace(slot=slot, name=x["name"]), first, base.host, base)
                asset.segment = SimpleNamespace(anchor=0, sigma=fp.raw(str(x["sigma"])))
                self.assets.append(asset)
                self.by_slot[slot] = asset
                self.listing_order.append(asset)
                self.issuer_slots[slot] = x
            self.assets.sort(key=lambda asset: asset.slot)
        self.host_order = market.hosts()
        self.link_config = links.settings(market.catalog)
        self.links = {host: links.HostLinks(self.link_config) for host in self.host_order}
        self.betas = links.compiled_betas(market, self.host_order, self.link_config)
        self.growth_records = {host: links.growth_record(market, host) for host in self.host_order}
        # A currency follows the peg of the country that issues it.
        self.currencies = [(market.assets[key]["slot"], market.assets[key]["issuer"], links.CurrencyLook(self.link_config))
                           for key in market.references() if "issuer" in market.assets[key]]
        self.economy, self.world = {}, {}
        self.world_ready, self.world_was = False, {}
        self.link_log = []  # the CWIC_LINK lines, as tuples
        self.week_active = False
        self.day = self.weekday = self.week = None
        self.last_session_day = None
        self.records = []
        self.sessions = []  # (day, slot, quote) for every trading session
        self.conversion = market.conversion()
        self.k = 0
        self.k_segment = None
        self.k_records = []  # (week, k) for every archived week

    def queue_shock(self, temporary, lasting, *, slot=None, host=None):
        """Signed fixed-point changes, targeting a slot, a host or all currently quoted shares and baskets."""
        if slot is not None and host is not None:
            raise ValueError("Choose either slot or host.")
        if not (DEVIATION_LIMITS[0] <= temporary <= DEVIATION_LIMITS[1]
                and PERSISTENT_LIMITS[0] <= ONE + lasting <= PERSISTENT_LIMITS[1]
                and (temporary or lasting)):
            raise ValueError("Invalid market shock.")
        affected = 0
        for asset in self.assets:
            if not asset.quote or (slot is not None and slot != asset.slot) or (host and host != asset.host):
                continue
            if slot is None and asset.host is None:
                continue  # news of the world's exchanges is not news of gold or a currency
            asset.next_add = fp.add(asset.next_add, temporary)
            asset.next_mult = fp.clamp(fp.multiply(asset.next_mult, ONE + lasting), ONE // 400, 400 * ONE)
            affected += 1
        return affected

    # --- cwic_stock_run_day -------------------------------------------------
    def run_day(self, day):
        self.day, self.weekday = game_day(day), day.weekday()
        self.week = (self.day - self.weekday - EPOCH_GAME_DAY) // 7
        self.k = self.read_k(self.week)
        for asset in self.assets:
            if asset.slot not in self.issuer_slots and asset.quote == 0 and asset.listed(self.day):
                self.open_listing(asset)
        self.market_day()

    def run(self, start, end):
        for day in game_days(start, end):
            self.run_day(day)
        return self.records

    def run_weeks(self, start, end):
        """Weekly closes only, from the Monday of start to the week of end. The closes are the same
        as those of run(): the sessions have a random state of their own."""
        if self.issuer_slots:
            # Midweek issues must take the basket on their actual opening day.
            return self.run(start - timedelta(days=start.weekday()), end + timedelta(days=6-end.weekday()))
        for week in range(week_of(start), week_of(end) + 1):
            self.week, self.weekday = week, 0
            self.day = EPOCH_GAME_DAY + 7 * week
            self.k = self.read_k(week)
            self.k_records.append((week, self.k))
            self.hosts_week()
            for asset in self.assets:
                if asset.quote == 0 and (asset.listed(self.day) or asset.listed(self.day + 4)):
                    self.open_listing(asset)
                if asset.quote > 0:
                    if asset.listed_from <= self.day:
                        self.week_step(asset)
                    asset.quote = asset.target_close
                    self.last_session_day = self.day + 4
                    self.archive(asset)
            self.end_listings(self.day + 5)
        return self.records

    # --- cwic_stock_read_k ----------------------------------------------------
    def read_k(self, week):
        """Treasury units per billion dollars in a week. The stretch stays loaded while the week is inside it."""
        if week > 2477:
            points = venture()["conversion_post_1992"]
            for lo, hi in zip(points, points[1:]):
                if week <= hi["week"]:
                    delta = fp.raw(str(hi["k"])) - fp.raw(str(lo["k"]))
                    return fp.raw(str(lo["k"])) + fp.divide(delta * (week - lo["week"]), (hi["week"]-lo["week"]) * ONE)
            return fp.raw(str(points[-1]["k"]))
        if self.k_segment is None or self.k_segment.week1 < week or self.k_segment.week0 > week:
            self.k_segment = self.conversion.segment(week)
        return level_in_segment(self.k_segment, week)

    # --- cwic_stock_open_listing ----------------------------------------------
    @staticmethod
    def benchmark(asset):
        return fp.clamp(fp.multiply(asset.base.level, ONE + asset.base.deviation), ONE // 1000, 600000 * ONE)

    def open_listing(self, asset):
        if asset.slot in self.issuer_slots:
            self.seed(asset)
            asset.opening_base = self.benchmark(asset)
            asset.quote = asset.open_quote = asset.target_close = asset.prior_close = asset.level = 100 * ONE
            return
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
        if asset.slot in self.issuer_slots:
            return fp.clamp(100 * fp.divide(self.benchmark(asset), asset.opening_base), ONE // 1000, 600000 * ONE)
        value = self.read_stretch(asset, week)
        if asset.base is not None:
            # A company share: its own stretch holds the ratio to its exchange's level of the same week.
            value = level_from(self.read_stretch(asset.base, week), value)
        return value

    # --- cwic_stock_read_stretch ----------------------------------------------
    def read_stretch(self, asset, week):
        """The line of the asset's own stretch at a week. The stretch stays loaded until the week passes its end."""
        if asset.segment is None or asset.segment.week1 < week:
            asset.segment = asset.path.segment(week)
        return level_in_segment(asset.segment, week)

    # --- cwic_stock_market_day ------------------------------------------------
    def market_day(self):
        if self.weekday < SESSIONS:
            new_week = not self.week_active
            self.week_active = True
            if new_week:
                self.hosts_week()
            for slot in self.issuer_slots:
                asset = self.by_slot[slot]
                if (not asset.quote and self.day >= asset.listed_from and slot not in self.backed
                        and not self.links[asset.host].closed and asset.base.quote):
                    self.open_listing(asset)
            for asset in self.listing_order:
                if asset.quote > 0:
                    if new_week:
                        self.week_step(asset)
                    self.session(asset)
            self.last_session_day = self.day
        elif self.week_active:
            self.week_active = False
            for asset in self.listing_order:
                if asset.quote > 0:
                    asset.quote = asset.target_close  # a week cut short by 29 February still closes
                    self.archive(asset)
            self.k_records.append((self.week, self.k))
            self.end_listings(self.day)

    # --- cwic_stock_find_endings and cwic_stock_end_listings --------------------
    def end_listings(self, day):
        """After the week is archived: a share whose last trading day has passed is quoted no more."""
        for asset in self.assets:
            if asset.quote > 0 and asset.listed_until is not None and day >= asset.listed_until:
                self.endings.append((self.week, asset.slot, asset.quote, asset.paid))
                asset.quote = asset.prior_close = asset.open_quote = asset.target_close = 0
                asset.next_add, asset.next_mult = 0, ONE

    # --- cwic_stock_links_week --------------------------------------------------
    def hosts_week(self):
        """The world's news, then every host in turn, before any price of the week is set."""
        events = links.compiled_events(self.link_config)
        first, self.world_ready = not self.world_ready, True
        for key, event in events.items():
            if event["scope"] != "world":
                continue
            held = bool(self.world.get(key))
            if held and not self.world_was.get(key) and not first:
                temporary, lasting, _size = event["move"]
                affected = self.queue_shock(temporary, lasting)
                self.link_log.append(("world", self.week, event["number"], temporary, lasting, affected))
            self.world_was[key] = held
        for number, host in enumerate(self.host_order, 1):
            shown, memory = self.economy.get(host, {}), self.links[host]
            before = (memory.growth["index"], memory.growth["weeks_left"])
            strikes = memory.week(self.week, self.day, shown.get("year_index", 0), shown.get("growth", 0),
                                  self.growth_records[host], shown.get("conditions", {}))
            growth = memory.growth
            if before != (growth["index"], growth["weeks_left"]):
                self.link_log.append(("growth", self.week, number, growth["index"], growth["factor"],
                                      growth["target"], growth["weeks_left"]))
            for key, temporary, lasting, size, spreads in strikes:
                reopens = key.endswith("_reopens")
                event = events[key[:-len("_reopens")] if reopens else key]
                affected = self.queue_shock(temporary, lasting, host=host) if temporary or lasting else 0
                self.link_log.append(("event", self.week, number, event["number"] + 100 * reopens,
                                      temporary, lasting, size, affected))
                if not spreads:
                    continue
                for reached_number, reached in enumerate(self.host_order, 1):
                    beta = self.betas.get((reached, host))
                    if not beta:
                        continue
                    move, idea = links.reach(size, beta, self.link_config)
                    if move:
                        affected = self.queue_shock(move, 0, host=reached)
                        self.link_log.append(("reach", self.week, reached_number, number, move, idea, affected))
            if shown.get("conditions", {}).get("nuclear_strike"):
                shown["conditions"]["nuclear_strike"] = False  # the pass takes the signal down
        for slot, issuer, look in self.currencies:
            if look.week(self.economy.get(issuer, {}).get("conditions", {}).get("peg_break")):
                affected = self.queue_shock(0, look.change, slot=slot)
                self.link_log.append(("currency", self.week, slot + 1, look.change, affected))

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
            push = fp.multiply(asset.segment.sigma, self.swing.get(asset.host, ONE))
            push = fp.multiply(fp.multiply(push, z), self.bridge[r])
            # A share of the price, not of the record: the week's change in percent is the same at any distance.
            push = fp.multiply(push, fp.add(asset.deviation, ONE))
            asset.deviation = fp.clamp(fp.add(fp.subtract(asset.deviation, pull), push), *DEVIATION_LIMITS)
        else:
            asset.deviation = 0
        asset.transient = fp.multiply(asset.transient, self.decay)
        struck = [] if asset.host is None else self.shocks.get((self.week, None), []) + self.shocks.get((self.week, asset.slot), [])
        for name in sorted(struck, key=SHOCK_ORDER.index):
            shock = self.shock_table[name]
            asset.persistent = fp.multiply(asset.persistent, fp.raw(str(shock["persistent"])))
            asset.transient = fp.add(asset.transient, fp.raw(str(shock["transient"])))
        if asset.next_add or asset.next_mult != ONE:
            asset.transient = fp.add(asset.transient, asset.next_add)
            asset.persistent = fp.multiply(asset.persistent, asset.next_mult)
            asset.next_add, asset.next_mult = 0, ONE
        asset.persistent = fp.clamp(asset.persistent, *PERSISTENT_LIMITS)
        asset.transient = fp.clamp(asset.transient, *DEVIATION_LIMITS)
        asset.growth = self.links[asset.host].growth["factor"] if self.wiggle and asset.host is not None else 0
        close = fp.multiply(asset.level, asset.persistent)
        close = fp.multiply(close, fp.add(asset.transient, ONE))
        close = fp.multiply(close, fp.add(asset.growth, ONE))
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
            push = fp.multiply(asset.segment.sigma, self.swing.get(asset.host, ONE))
            push = fp.multiply(fp.multiply(fp.multiply(push, DAILY_SHARE), z), self.bridge[r])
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


# --- Orders: cwic_stock_price_order and cwic_stock_execute_order --------------

def fee_rates(market, asset, day):
    """What the asset's venue charges on a game day, as fractions: (on a purchase, on a sale)."""
    if asset in market.assets:
        venue = next(row["venue"] for row in market.catalog["listings"] if row["asset"] == asset)
    else:
        venue = next(x["venue"] for x in issuers() if x["key"].lower() == asset.lower())
    step = None
    for fee in market.catalog["venues"][venue]["fees"]:
        if game_day(iso_date(fee["from"])) <= day:
            step = fee
    if step is None and market.catalog["venues"][venue]["host"] is None:
        return 0, 0  # a reference price: no exchange, no charge
    return tuple(fp.raw(f"{step[side] / 100:.5f}") for side in ("buy_percent", "sell_percent"))


def fee_rate(market, asset, day, buying=True, controlled=False, rule=None):
    """The charge on one order. controlled: the seller is not the host, and the host holds heavy capital controls.
    rule: the pair of charges a rule of the host's sets in place of the record's (cwic_st_fee_buy, cwic_st_fee_sell)."""
    rate = (rule or fee_rates(market, asset, day))[0 if buying else 1]
    if controlled and not buying:
        rate = fp.add(rate, links.controlled_sale_fee(links.settings(market.catalog)))
    return rate


def float_lots(market, asset):
    """Lots that all holders together may own: the capped share of the sourced market value."""
    if asset not in market.assets and any(x["key"].lower() == asset.lower() for x in issuers()):
        return None  # No historical float is imputed to a simulated listing.
    value = market.assets[asset].get("market_value")
    if value is None:
        return None
    points = market.path(asset).level(week_of(iso_date(value["date"]))) / ONE
    lot_millions = points * ONE / LOT_DIVISOR
    return max(1, int(market.catalog["engine"]["caps"]["asset_share"] * value["usd_billions"] * 1000 / lot_millions))


def gdp_limit_factor(market):
    """Thousandths of a treasury unit of holdings allowed per unit of output."""
    return fp.raw(f"{market.catalog['engine']['caps']['gdp_share'] * 1000:.5f}")


def unit_price(price, k):
    """One lot in thousandths of a treasury unit.

    The quote divided by 100 is the lot in millions of dollars (exact: three
    decimals become five); k treasury units for a billion dollars is k
    thousandths for a million.
    """
    return fp.multiply(fp.divide(price, LOT_DIVISOR), k)


def fill_order(unit, lots, rate, cash):
    """Settle a signed number of lots at a price per lot, from and into the fund's own cash.

    The venue, the size of the order and the caps are checked by the caller.
    """
    count = abs(lots) * ONE
    gross = fp.multiply(unit, count)
    fee = fp.divide(fp.round_whole(fp.multiply(fp.multiply(gross, rate), THOUSAND)), THOUSAND)
    if lots > 0:
        cost = fp.add(gross, fee)
        if cost > cash:
            return Fill(NO_CASH, 0, unit, gross, fee, 0)
        return Fill(BOUGHT, lots, unit, gross, fee, -cost)
    return Fill(SOLD, lots, unit, gross, fee, fp.subtract(gross, fee))


class Portfolio:
    """The listed holdings of a country's state fund, settled as cwic_stock_execute_order settles them.

    cash is the fund's own, not the treasury's. It, cost, realised and fees are
    thousandths of a treasury unit, kept to the last decimal: no rounding, no carry.
    """

    def __init__(self, cash, slots):
        self.cash = cash
        self.lots, self.cost = [0] * slots, [0] * slots
        self.cost_total = self.realised = self.fees = 0

    def order(self, slot, lots, price, rate, k, gdp_limit=None, float_lots=None, lots_out=0,
              venue_open=True, in_default=False):
        """Returns (result code, Fill or None).

        price is the quote in points, rate the venue's charge for this side, k
        the week's treasury units per billion dollars. gdp_limit is in
        thousandths of a treasury unit; None means no cap applies.
        """
        count = abs(lots)
        if price <= 0 or k <= 0 or not venue_open:
            return VENUE_SHUT, None
        if lots > 0 and in_default:
            return IN_DEFAULT, None
        if lots < 0 and self.lots[slot] < count:
            return NO_LOTS, None
        if not 1 <= count <= LARGEST_ORDER:
            return TOO_LARGE, None
        unit = unit_price(price, k)
        if fp.multiply(unit, count * ONE) > LARGEST_GROSS:
            return TOO_LARGE, None
        fill = fill_order(unit, lots, rate, self.cash)
        if lots > 0:
            cost = fp.add(fill.gross, fill.fee)
            if gdp_limit is not None and fp.add(self.cost_total, cost) > gdp_limit:
                return OVER_GDP_CAP, None
            if float_lots is not None and lots_out + count > float_lots:
                return OVER_ASSET_CAP, None
            if fill.result == NO_CASH:
                return NO_CASH, fill
            self.cash = fp.add(self.cash, fill.cash)
            self.lots[slot] += count
            self.cost[slot] = fp.add(self.cost[slot], cost)
            self.cost_total = fp.add(self.cost_total, cost)
            self.fees = fp.add(self.fees, fill.fee)
            return BOUGHT, fill
        # The lots sold leave at the average cost of the position. Divided first: the product of a
        # large cost and a large count would leave the range the game computes exactly.
        basis = self.cost[slot]
        if count < self.lots[slot]:
            basis = fp.multiply(fp.divide(self.cost[slot], self.lots[slot] * ONE), count * ONE)
        self.cash = fp.add(self.cash, fill.cash)
        self.lots[slot] -= count
        self.cost[slot] = fp.subtract(self.cost[slot], basis)
        self.cost_total = fp.subtract(self.cost_total, basis)
        self.realised = fp.add(self.realised, fp.subtract(fp.subtract(fill.gross, fill.fee), basis))
        self.fees = fp.add(self.fees, fill.fee)
        return SOLD, fill

    # --- cwic_stock_pay_out (one share) ---------------------------------------
    def pay_out(self, slot, price, k):
        """The listing ended: every lot goes at this price (0: for nothing), without commission or limit on size."""
        gross = fp.multiply(unit_price(price, k), self.lots[slot] * ONE)
        self.cash = fp.add(self.cash, gross)
        self.realised = fp.add(self.realised, fp.subtract(gross, self.cost[slot]))
        self.cost_total = fp.subtract(self.cost_total, self.cost[slot])
        self.lots[slot] = self.cost[slot] = 0
        return gross

    def value(self, quotes, k):
        """The holdings at today's quotes: (thousandths of a treasury unit, millions of dollars)."""
        treasury = dollars = 0
        for lots, quote in zip(self.lots, quotes):
            treasury = fp.add(treasury, fp.multiply(lots * ONE, unit_price(quote, k)))
            dollars = fp.add(dollars, fp.multiply(lots * ONE, fp.divide(quote, LOT_DIVISOR)))
        return treasury, dollars


# --- Older campaigns (CWIC_Stock_Market_Migration.txt) -------------------------

def migrate_lots(lots, cost, quotes, k, unlisted=(), carry=0):
    """cwic_stock_migrate_lots: a book of engine 2 moves to the lots of engine 3.

    Engine 2 held lots a hundred times larger and charged a dollar as a
    treasury unit. Each holding keeps the value those rules gave it (old
    lots x quote, in thousandths of a treasury unit): it becomes as many
    whole new lots as that value buys at the day's quote and k, and what is
    left over is paid back as a sale without commission. Multiplying the
    lots by a hundred instead would hand every holder k times the value.
    Returns (lots, cost, realised, whole thousandths paid to the treasury, the fraction carried).
    """
    if k <= 0:
        raise ValueError("The lots are migrated once the week's k is known.")
    lots, cost, realised, back = list(lots), list(cost), 0, carry
    for slot, old in enumerate(lots):
        if old == 0 or quotes[slot] <= 0:
            continue
        value = fp.multiply(old * ONE, quotes[slot])
        unit = unit_price(quotes[slot], k)
        kept = 0 if slot in unlisted else fp.divide(value, unit)
        kept = fp.subtract(kept, fp.mod(kept, ONE))
        refund = fp.subtract(value, fp.multiply(kept, unit))
        basis = fp.multiply(fp.divide(cost[slot], value), refund) if kept else cost[slot]
        lots[slot] = kept // ONE
        cost[slot] = fp.subtract(cost[slot], basis)
        realised = fp.add(realised, fp.subtract(refund, basis))
        back = fp.add(back, refund)
    part = fp.mod(back, ONE)
    return lots, cost, realised, fp.subtract(back, part), part


def close_book(lots, cost, options, quotes, k, carry=0):
    """cwic_stock_close_book: engine 5 takes governments out of dealing, so a country's whole book is paid out once.

    Every lot goes at the week's quote and every open option contract at what it is worth if used today,
    without commission. options: (slot, 1 call or -1 put, strike, contracts, cost). The treasury is paid in
    whole thousandths of its unit; the fraction left, below one, is dropped with the book.
    Returns (whole thousandths paid, the gain over what the positions cost, positions closed).
    """
    due, realised, closed = carry, 0, 0
    for slot, held in enumerate(lots):
        if held > 0:
            gross = fp.multiply(unit_price(quotes[slot], k), held * ONE)
            due, closed = fp.add(due, gross), closed + 1
            realised = fp.add(realised, fp.subtract(gross, cost[slot]))
    for slot, kind, strike, contracts, paid in options:
        worth = fp.multiply(fp.subtract(quotes[slot], strike), kind * ONE)
        gross = fp.multiply(unit_price(fp.at_least(worth, 0), k), contracts * ONE)
        due, closed = fp.add(due, gross), closed + 1
        realised = fp.add(realised, fp.subtract(gross, paid))
    return fp.subtract(due, fp.mod(due, ONE)), realised, closed


def k_log_line(week, k):
    """The CWIC_MKT_K line the game writes at the weekend."""
    return ";".join(["CWIC_MKT_K", fp.show(week * ONE, 0), fp.show(k, 5)])


def replay(market, fixed_seed=1, start=None, end=None, **options):
    engine = Engine(market, fixed_seed=fixed_seed, **options)
    engine.run(start or date(1949, 5, 23), end or market.coverage_end)
    return engine
