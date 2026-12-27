"""How the market and the economy move each other.

Three things, each a pure function so the pack compiler, the reference engine
and the tests share one definition:

1. The growth factor of an exchange host. Once a year the campaign's real
   growth is set against the host's growth in history; what counts is the
   change of pace, the gap less its own mean over the last five readings, so a
   standing bias of the economy model leaves prices on the record. The factor
   walks to its target over thirteen weekly steps. Game arithmetic throughout
   (counts of hundred-thousandths, see fixedpoint.py).
2. Contagion betas between hosts, from the monthly changes of their exchange
   baskets over the months both have a published figure.
3. The event table: which conditions of the economy move prices, by how much,
   what part spreads abroad, and what a spreading fall does to the host it
   reaches.

Every size here is a design value, not a sourced one. DEFAULTS holds them in one
place; the catalogue may override any of them under engine.links.

Names follow the catalogue's engine.shocks: "persistent" multiplies the lasting
factor, "transient" adds to the passing one (which fades by 4 percent a week).
The content API takes them as lasting_change = persistent - 1 and
temporary_change = transient.
"""

import copy
import math

from fixedpoint import SCALE, add, clamp, divide, multiply, raw, subtract

# Units of the economy's yearly reading (CWIC_real_gdp_growth_yoy): percent x 100, so 375 is 3.75 percent.
GROWTH_UNITS_PER_ONE = 10000

DEFAULTS = {
    "growth": {
        "gain": 2,            # price response to one unit of change of pace (2: one point of growth, two percent)
        "cap": 0.2,           # the factor never leaves -cap .. +cap
        "walk_weeks": 13,     # weekly steps from the old factor to the new target
        "memory_years": 5,    # readings in the trailing mean
    },
    "contagion": {
        "minimum_months": 36,     # fewer common months than this: no link
        "tremor_at": -0.05,       # a spread move at or below this gives the host "Market tremor"
        "panic_at": -0.12,        # at or below this, "Financial panic" instead
        "tremor_days": 180,
        "panic_days": 365,
        "panic_credit_progress": -10,
        "tremor_modifiers": {"stability_factor": -0.02, "consumer_goods_factor": 0.02},
        "panic_modifiers": {"stability_factor": -0.05, "consumer_goods_factor": 0.05},
    },
    "episodes": {
        "gap_weeks": 26,          # a tiered condition away for longer than this ends its episode: the next one pays in full
        # The first looks at a host only take stock. The economy seeds its crisis flags country by country
        # through the first day of a campaign, after the market's first look, and settles them over its first
        # monthly rounds: none of that is news. Eight weeks hold two of those rounds.
        "settle_weeks": 8,
    },
    "corporate": {
        "factor_at_most": 0.8,    # a listed corporation whose own factor is at or below this ...
        "timer_months": 6,        # ... keeps its investment shock timer at this many months or more
        "seizure_transient": -0.03,
        "seizure_floor_a_year": -0.15,
    },
    # scope: "host" (every listing of the country), "world" (every listing), "asset" (one listing).
    # tiers: the whole move owed once that tier has been reached in one episode; a later tier pays the difference.
    # detect (events without tiers): "edge" strikes in the week the condition first holds; "signal" is a flag an
    # on_action raises and the weekly pass takes down; "close" shuts the exchange while the condition holds.
    # currency_persistent: what a broken peg does to the price of the country's money, where the pack quotes it.
    "events": {
        "financial_crisis": {
            "condition": "CWIC_CRISIS_FINANCIAL_CREDIT", "scope": "host", "spreads": True,
            "tiers": {"MEDIUM": {"transient": -0.05}, "HIGH": {"transient": -0.10}, "EXTREME": {"transient": -0.20}},
        },
        "capital_flight": {
            "condition": "CWIC_COMPOUND_CAPITAL_FLIGHT", "scope": "host", "spreads": True,
            "tiers": {"MEDIUM": {"transient": -0.05}, "HIGH": {"transient": -0.10}, "EXTREME": {"transient": -0.15}},
        },
        "collapse_spiral": {
            "condition": "CWIC_COMPOUND_COLLAPSE_SPIRAL", "scope": "host", "spreads": True,
            "tiers": {"HIGH": {"persistent": 0.90, "transient": -0.15}},
        },
        "peg_break": {
            "condition": "CWIC_fx_pegged_currency_break", "scope": "host", "spreads": True, "detect": "edge",
            "persistent": 0.90, "transient": -0.05, "currency_persistent": 0.85,
        },
        "capital_controls": {
            "condition": "CWIC_capital_controls_heavy", "scope": "host", "spreads": False, "detect": "edge",
            "transient": -0.05, "foreign_sell_fee_percent": 15,
        },
        "leaves_market_economy": {
            "condition": "not cwic_mnc_host_open_market", "scope": "host", "spreads": True, "detect": "close",
            "closes_exchange": True, "reopen_persistent": 0.5, "spread_as": -0.25,
        },
        "nuclear_strike": {
            "condition": "on_nuke_drop", "scope": "host", "spreads": True, "detect": "signal",
            "persistent": 0.75, "transient": -0.20,
        },
        "first_nuclear_use": {
            "condition": "wmd_first_nuke", "scope": "world", "spreads": False, "detect": "edge",
            "transient": -0.15,
        },
    },
}
TIER_ORDER = ("LOW", "MEDIUM", "HIGH", "EXTREME")
# Limits of the content API's shock calls (CONTENT_API.md).
TEMPORARY_LIMITS = (-0.9, 9.0)
LASTING_LIMITS = (-0.95, 19.0)


def settings(catalog=None):
    """DEFAULTS with the catalogue's engine.links laid over them."""
    result = copy.deepcopy(DEFAULTS)
    override = (catalog or {}).get("engine", {}).get("links", {})
    for section, values in override.items():
        if section == "events":
            for key, event in values.items():
                result["events"].setdefault(key, {}).update(event)
        else:
            result[section].update(values)
    validate(result)
    return result


def validate(config):
    growth = config["growth"]
    if not (growth["gain"] > 0 and 0 < growth["cap"] < 1 and growth["walk_weeks"] >= 1 and growth["memory_years"] >= 1):
        raise ValueError("Growth settings need a positive gain, a cap between 0 and 1 and whole positive spans.")
    contagion = config["contagion"]
    if not contagion["panic_at"] < contagion["tremor_at"] < 0:
        raise ValueError("The panic threshold must lie below the tremor threshold, both below zero.")
    if config["episodes"]["gap_weeks"] < 1 or config["episodes"]["settle_weeks"] < 1:
        raise ValueError("An episode needs a gap of at least a week, and the market at least one look to take stock.")
    for key, event in config["events"].items():
        if event.get("scope") not in ("host", "world", "asset"):
            raise ValueError(f"Event {key} needs a scope.")
        if "tiers" not in event and event.get("detect") not in ("edge", "signal", "close"):
            raise ValueError(f"Event {key} needs tiers or a way to detect it.")
        moves = list(event.get("tiers", {}).values()) or [event]
        if "tiers" in event and any(tier not in TIER_ORDER for tier in event["tiers"]):
            raise ValueError(f"Event {key} names an unknown tier.")
        for move in moves:
            temporary, lasting = api_arguments(move)
            if not (TEMPORARY_LIMITS[0] <= temporary <= TEMPORARY_LIMITS[1]
                    and LASTING_LIMITS[0] <= lasting <= LASTING_LIMITS[1]):
                raise ValueError(f"Event {key} asks for a move outside what the shock call accepts.")
        if "tiers" in event:
            sizes = [size_of(event["tiers"][tier]) for tier in TIER_ORDER if tier in event["tiers"]]
            if sizes != sorted(sizes, reverse=True):
                raise ValueError(f"The tiers of {key} must not shrink as they rise.")


# ---------------------------------------------------------------------------
# 1. Growth factor (game arithmetic)

def new_growth_state():
    """One host's growth memory. All values are counts of hundred-thousandths."""
    return {"factor": 0, "target": 0, "step": 0, "weeks_left": 0, "gaps": [], "index": 0}


def growth_reading(state, year_index, campaign, historical, config=None):
    """Take the economy's yearly reading for one host.

    year_index is the economy's own count of yearly rolls for the country
    (cwic_gdp_year_index): the reading is new when it has moved. The roll that
    makes it 1 only sets the economy's baseline (its growth figure is zero), so
    it is skipped. campaign and historical are in the economy's units
    (percent x 100), as counts.

    historical is None for a year the record does not cover: the factor then
    walks back to zero and the year leaves no gap behind.

    Returns the pace (gap less its trailing mean) or None when nothing was read.
    """
    growth = (config or DEFAULTS)["growth"]
    if year_index <= state["index"]:
        return None
    state["index"] = year_index
    if year_index <= 1:
        return None
    if historical is None:
        state["target"] = 0
        state["weeks_left"] = growth["walk_weeks"]
        state["step"] = divide(subtract(0, state["factor"]), growth["walk_weeks"] * SCALE)
        return None
    gap = subtract(campaign, historical)
    if state["gaps"]:
        total = 0
        for value in state["gaps"]:
            total = add(total, value)
        pace = subtract(gap, divide(total, len(state["gaps"]) * SCALE))
    else:
        pace = 0  # the first full year only sets the level the later ones are measured from
    state["gaps"] = (state["gaps"] + [gap])[-growth["memory_years"]:]
    cap = raw(growth["cap"])
    gain = divide(raw(growth["gain"]), raw(GROWTH_UNITS_PER_ONE))
    state["target"] = clamp(multiply(pace, gain), -cap, cap)
    state["weeks_left"] = growth["walk_weeks"]
    state["step"] = divide(subtract(state["target"], state["factor"]), growth["walk_weeks"] * SCALE)
    return pace


def growth_week(state):
    """One weekly step of the walk. Returns the factor the week's prices use."""
    if state["weeks_left"] > 0:
        state["weeks_left"] -= 1
        # The last step lands on the target itself, so thirteen truncated steps leave no remainder.
        state["factor"] = state["target"] if state["weeks_left"] == 0 else add(state["factor"], state["step"])
    return state["factor"]


def growth_path(readings, weeks_between=52, config=None):
    """The factor week by week for a list of (campaign, historical) yearly readings, as fractions.

    A convenience for reports and tests: the first reading is the economy's
    baseline roll, each later one arrives weeks_between weeks after the one before.
    """
    state = new_growth_state()
    path = []
    for number, (campaign, historical) in enumerate(readings, 1):
        growth_reading(state, number, raw(campaign), raw(historical), config)
        for _ in range(weeks_between):
            path.append(growth_week(state) / SCALE)
    return path


# ---------------------------------------------------------------------------
# 2. Contagion betas (compile time, ordinary floating point)

def monthly_changes(market, asset):
    """{(year, month): log change from the month before} over the asset's published monthly figures.

    Only a figure whose period lies within one calendar month counts, and only
    a change between two consecutive months of the same kind (two averages or
    two closes), so a yearly stretch or a change of series gives no change.
    """
    from history_path import chain_observations

    months = {}
    for observation, value, _basis in chain_observations(market, asset):
        same_month = (observation.start.year, observation.start.month) == (observation.end.year, observation.end.month)
        if same_month and (observation.kind == "average" or observation.end.day >= 25):
            months[(observation.end.year, observation.end.month)] = (float(value), observation.kind)
    changes = {}
    for (year, month), (value, kind) in months.items():
        before = (year - (month == 1), (month - 2) % 12 + 1)
        if before in months and months[before][1] == kind:
            changes[(year, month)] = math.log(value / months[before][0])
    return changes


def beta(changes_of_b, changes_of_a, minimum_months=36):
    """How much of A's move B has shared: the regression slope of B's monthly changes on A's.

    Returns (beta kept between 0 and 1, the slope as computed, common months).
    With too few common months, or no variation in A, the beta is 0.
    """
    common = sorted(set(changes_of_b) & set(changes_of_a))
    if len(common) < minimum_months:
        return 0.0, None, len(common)
    a = [changes_of_a[month] for month in common]
    b = [changes_of_b[month] for month in common]
    mean_a, mean_b = sum(a) / len(a), sum(b) / len(b)
    variance = sum((x - mean_a) ** 2 for x in a)
    if variance == 0:
        return 0.0, None, len(common)
    slope = sum((x - mean_a) * (y - mean_b) for x, y in zip(a, b)) / variance
    return min(max(slope, 0.0), 1.0), slope, len(common)


def host_baskets(market):
    """{host tag: asset key} for every host with an exchange basket (the first listed, by slot)."""
    venues = market.catalog["venues"]
    result = {}
    for listing in market.catalog["listings"]:
        asset = market.assets[listing["asset"]]
        host = venues[listing["venue"]]["host"]
        if asset.get("kind") == "basket" and (host not in result or asset["slot"] < market.assets[result[host]]["slot"]):
            result[host] = listing["asset"]
    return result


def beta_table(market, config=None):
    """{(host reached, host of origin): (beta, slope, months)} for every ordered pair of exchange hosts."""
    minimum = (config or DEFAULTS)["contagion"]["minimum_months"]
    baskets = host_baskets(market)
    changes = {host: monthly_changes(market, asset) for host, asset in baskets.items()}
    return {(reached, origin): beta(changes[reached], changes[origin], minimum)
            for reached in baskets for origin in baskets if reached != origin}


# ---------------------------------------------------------------------------
# 3. Events and what spreads

def size_of(move):
    """The whole immediate move of a shock on the price: persistent x (1 + transient) - 1."""
    # Avoid losing precision in (1 + transient) - 1 at the contagion thresholds.
    persistent = move.get("persistent", 1.0)
    return (persistent - 1.0) + persistent * move.get("transient", 0.0)


def api_arguments(move):
    """(temporary_change, lasting_change) for the content API's shock calls."""
    return move.get("transient", 0.0), move.get("persistent", 1.0) - 1.0


def tier_move(event, reached, paid=None):
    """What a tiered event still owes when its condition reaches a tier.

    paid is the highest tier already paid in this episode (None for a fresh
    one). Returns a move (persistent, transient) or None when nothing is owed:
    the tier is not in the table, or it is not above the one already paid.
    """
    tiers = event["tiers"]
    rank = TIER_ORDER.index(reached)
    owed = [tier for tier in TIER_ORDER[:rank + 1] if tier in tiers]
    if not owed or (paid is not None and TIER_ORDER.index(paid) >= TIER_ORDER.index(owed[-1])):
        return None
    now = tiers[owed[-1]]
    before = [tier for tier in owed if paid is not None and TIER_ORDER.index(tier) <= TIER_ORDER.index(paid)]
    if not before:
        return {"persistent": now.get("persistent", 1.0), "transient": now.get("transient", 0.0)}
    earlier = tiers[before[-1]]
    return {"persistent": now.get("persistent", 1.0) / earlier.get("persistent", 1.0),
            "transient": now.get("transient", 0.0) - earlier.get("transient", 0.0)}


def spread(event, move, origin, betas, config=None):
    """What a spreading move at one host does to each other host.

    Returns {host: {"transient": beta x size, "idea": None, "tremor" or "panic"}}
    for hosts with a positive beta. Only a fall gives a penalty, and never to
    the host of origin. An event that closes the exchange has no price move of
    its own; it spreads as its "spread_as" size.
    """
    if not event.get("spreads"):
        return {}
    contagion = (config or DEFAULTS)["contagion"]
    size = event["spread_as"] if event.get("closes_exchange") else size_of(move)
    result = {}
    for (reached, source), (value, _slope, _months) in betas.items():
        if source != origin or value <= 0:
            continue
        transient = max(value * size, TEMPORARY_LIMITS[0])
        idea = "panic" if transient <= contagion["panic_at"] else "tremor" if transient <= contagion["tremor_at"] else None
        result[reached] = {"transient": transient, "idea": idea}
    return result


def corporate_timer(persistent, transient, timer, config=None):
    """The investment shock timer (months) of a listed corporation after the market's monthly look.

    While the share's own factor, persistent x (1 + transient), is at or below
    the floor, the timer is kept at the set number of months or more; it is
    never lowered here (the corporations' own pass counts it down).
    """
    corporate = (config or DEFAULTS)["corporate"]
    if persistent * (1.0 + transient) <= corporate["factor_at_most"]:
        return max(timer, corporate["timer_months"])
    return timer


# ---------------------------------------------------------------------------
# 4. A host's week, as CWIC_Stock_Market_Links.txt runs it (game arithmetic)

FIRST_YEAR = 1949
FIRST_YEAR_DAY = 711492  # history_path.game_day(date(1949, 1, 1))
NO_FIGURE = 1000000 * SCALE  # stands in the game's growth table for a year the record does not cover
IDEAS = (None, "tremor", "panic")  # the number a reach line logs


def count(value):
    """A design value as the game holds it: rounded to five decimals."""
    return raw(f"{value:.5f}")


def market_year(day):
    """The calendar year of a market day (history_path.game_day), by the arithmetic the script uses.

    Four years from 1949 are 1461 days, the leap day closing the fourth (1952, 1956 and so on): right until 2100.
    """
    block, rest = divmod(day - FIRST_YEAR_DAY, 1461)
    return FIRST_YEAR + 4 * block + min(rest // 365, 3)


def tier_rank(tier):
    """1 for LOW to 4 for EXTREME; 0 stands for no tier."""
    return TIER_ORDER.index(tier) + 1


def move_counts(move):
    """(temporary change, lasting change, the whole move that spreads) as counts."""
    temporary, lasting = api_arguments(move)
    return count(temporary), count(lasting), count(size_of(move))


def compiled_events(config=None):
    """The event table as the game holds it, in table order.

    {key: {"number", "scope", "condition", "spreads", "kind", ...}} with
      kind "tiers":  "ranks" (the tiers of the table) and "steps" {(rank paid, rank reached): move};
      kind "edge" and "signal": "move";
      kind "close":  "spread_size" (what the closing spreads as) and "reopen" (the move when it opens again).
    A move is move_counts' triple. Events of one listing (scope "asset") are left to the company shares.
    """
    result = {}
    for number, (key, event) in enumerate((config or DEFAULTS)["events"].items(), 1):
        if event["scope"] == "asset":
            continue
        entry = {"number": number, "scope": event["scope"], "condition": event["condition"],
                 "spreads": bool(event.get("spreads"))}
        if "tiers" in event:
            ranks = sorted(tier_rank(tier) for tier in event["tiers"])
            steps = {}
            for reached in ranks:
                for paid in [0] + [rank for rank in ranks if rank < reached]:
                    move = tier_move(event, TIER_ORDER[reached - 1], TIER_ORDER[paid - 1] if paid else None)
                    steps[(paid, reached)] = move_counts(move)
            entry.update(kind="tiers", ranks=ranks, steps=steps)
        elif event["detect"] == "close":
            entry.update(kind="close", spread_size=count(event["spread_as"]),
                         reopen=(0, count(event["reopen_persistent"] - 1.0), 0))
        else:
            entry.update(kind=event["detect"], move=move_counts(event))
        result[key] = entry
    return result


def compiled_betas(market, hosts, config=None):
    """{(host reached, host of origin): beta as a count} for the pairs with a link, hosts in the given order."""
    table = beta_table(market, config)
    result = {}
    for origin in hosts:
        for reached in hosts:
            value = count(table.get((reached, origin), (0.0, None, 0))[0])
            if reached != origin and value > 0:
                result[(reached, origin)] = value
    return result


def growth_record(market, host):
    """{year: the host's growth in history as a count, in the economy's units (percent x 100)}."""
    return {year: raw(str(percent * 100)) for (tag, year), percent in market.host_growth.items() if tag == host}


def episode(reached, paid, seen, week, gap_weeks):
    """One weekly look at a tiered condition. Returns (whether a move is owed, paid, seen).

    reached is the highest tier of the table that holds (0 for none), paid the highest already paid in the
    episode, seen the week the condition last held. The episode ends in a week that finds the condition away
    for longer than the gap. Only a look at its absence ends it: a jump in the calendar (a market switched
    off for a time) makes no news of a crisis that never went away.
    """
    if reached > 0:
        seen = week
    elif paid > 0 and week - seen > gap_weeks:
        paid = 0
    return reached > paid, paid, seen


def controlled_sale_fee(config=None):
    """What a holder from abroad pays on top of the venue's charge to sell while the host holds heavy capital
    controls, as a count of the fraction (cwic_stock_read_fee)."""
    return count((config or DEFAULTS)["events"]["capital_controls"]["foreign_sell_fee_percent"] / 100)


class CurrencyLook:
    """The weekly look at one currency (cwic_stock_links_currency): the week its country's peg breaks, it falls for good.

    The first passes only take stock, as a host's do.
    """

    def __init__(self, config=None):
        config = config or settings()
        self.settle = config["episodes"]["settle_weeks"]
        self.change = count(config["events"]["peg_break"]["currency_persistent"] - 1.0)
        self.looks, self.broke = 0, False

    def week(self, held):
        first = self.looks < self.settle
        self.looks += first
        falls = bool(held) and not self.broke and not first
        self.broke = bool(held)
        return falls


def reach(size, beta, config=None):
    """What a spreading move does at a host it reaches: (passing change as a count, idea number)."""
    contagion = (config or DEFAULTS)["contagion"]
    move = clamp(multiply(size, beta), count(TEMPORARY_LIMITS[0]), count(TEMPORARY_LIMITS[1]))
    idea = 2 if move <= count(contagion["panic_at"]) else 1 if move <= count(contagion["tremor_at"]) else 0
    return move, idea


class HostLinks:
    """One exchange host's memory, and its weekly pass (cwic_stock_host_week)."""

    def __init__(self, config=None):
        self.config = config or settings()
        self.events = compiled_events(self.config)
        self.growth = new_growth_state()
        self.looks = 0  # weekly looks that only took stock, up to the settling span
        self.closed = False
        self.paid, self.seen, self.was = {}, {}, {}

    def week(self, week, day, year_index, campaign, record, conditions):
        """One weekly pass. Returns the week's strikes in order: (event key, temporary, lasting, size, spreads).

        record: {year: historical growth as a count, in the economy's units}. conditions: what holds at the host:
        a tier name (or None) for a tiered event, True or False for the others; "leaves_market_economy" is True
        while the host is not a market economy. The first passes (episodes.settle_weeks) only take stock: what
        holds by then is not news.
        A reopening comes back as the closing event's key with "_reopens" added.
        """
        growth_reading(self.growth, year_index, campaign, record.get(market_year(day) - 1), self.config)
        growth_week(self.growth)
        first = self.looks < self.config["episodes"]["settle_weeks"]
        self.looks += first
        gap = self.config["episodes"]["gap_weeks"]
        strikes = []
        for key, event in self.events.items():
            if event["scope"] != "host":
                continue
            held = conditions.get(key)
            if event["kind"] == "tiers":
                reached = max((rank for rank in event["ranks"] if held and rank <= tier_rank(held)), default=0)
                owed, paid, seen = episode(reached, self.paid.get(key, 0), self.seen.get(key, 0), week, gap)
                if owed:
                    strikes.append((key, *event["steps"][(paid, reached)], event["spreads"]))
                    paid = reached
                self.paid[key], self.seen[key] = paid, seen
            elif event["kind"] == "signal":
                if held:
                    strikes.append((key, *event["move"], event["spreads"]))
            elif event["kind"] == "edge":
                if held and not self.was.get(key):
                    strikes.append((key, *event["move"], event["spreads"]))
                self.was[key] = bool(held)
            elif not first:  # close
                if held and not self.was.get(key):
                    self.closed = True
                    strikes.append((key, 0, 0, event["spread_size"], event["spreads"]))
                elif not held and self.closed:
                    self.closed = False
                    strikes.append((key + "_reopens", *event["reopen"], False))
                self.was[key] = bool(held)
            else:
                self.was[key] = bool(held)
        return [] if first else strikes
