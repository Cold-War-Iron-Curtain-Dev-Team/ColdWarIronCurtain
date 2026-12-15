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
    },
    "corporate": {
        "factor_at_most": 0.8,    # a listed corporation whose own factor is at or below this ...
        "timer_months": 6,        # ... keeps its investment shock timer at this many months or more
        "seizure_transient": -0.03,
        "seizure_floor_a_year": -0.15,
    },
    # scope: "host" (every listing of the country), "world" (every listing), "asset" (one listing).
    # tiers: the whole move owed once that tier has been reached in one episode; a later tier pays the difference.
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
            "condition": "CWIC_fx_pegged_currency_break", "scope": "host", "spreads": True,
            "persistent": 0.90, "transient": -0.05, "currency_persistent": 0.85,
        },
        "capital_controls": {
            "condition": "CWIC_capital_controls_heavy", "scope": "host", "spreads": False,
            "transient": -0.05, "foreign_sell_fee_percent": 15,
        },
        "leaves_market_economy": {
            "condition": "not cwic_mnc_host_open_market", "scope": "host", "spreads": True,
            "closes_exchange": True, "reopen_persistent": 0.5, "spread_as": -0.25,
        },
        "nuclear_strike": {
            "condition": "on_nuke_drop", "scope": "host", "spreads": True,
            "persistent": 0.75, "transient": -0.20,
        },
        "first_nuclear_use": {
            "condition": "wmd_first_nuke", "scope": "world", "spreads": False,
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
    for key, event in config["events"].items():
        if event.get("scope") not in ("host", "world", "asset"):
            raise ValueError(f"Event {key} needs a scope.")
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

    Returns the pace (gap less its trailing mean) or None when nothing was read.
    """
    growth = (config or DEFAULTS)["growth"]
    if year_index <= state["index"]:
        return None
    state["index"] = year_index
    if year_index <= 1:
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
