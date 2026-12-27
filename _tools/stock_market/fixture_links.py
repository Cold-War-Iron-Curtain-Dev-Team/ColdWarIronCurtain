"""Part J of the disposable native market fixture: the market's weekly look at the economy.

The fixture cannot run the economy, so it plays its part: it sets the yearly growth figure, the crisis
flags and the other conditions on the exchange hosts by hand, steps the market through the weeks, and the
checker replays the same schedule in the reference (links.HostLinks, engine_reference.Engine.hosts_week).
Compared: every CWIC_LINK line (growth walk, events, what reaches other hosts, world news), every weekly
close (so the growth factor and every queued move are in the prices), and the ideas left on the hosts.
"""
from datetime import date, timedelta

import engine_reference as er
import fixedpoint as fp
import links
from build_links import CLOSED_FLAG, SIGNAL_FLAG

ONE = fp.SCALE
SEED = 577
START = date(1989, 1, 2)  # a Monday; every host has a listing by then
WEEKS = 119
EARLY = date(1951, 1, 1)  # a Monday; the record has no South African figure for 1950
EARLY_WEEKS = 15
PLANNED_FLAG = "cwic_stock_links_fixture_planned"

# (week, change). Changes:
#   ("index", host, the economy's yearly roll count, its growth figure in percent x 100)
#   ("tier", host, event, tier or None)      a tiered condition
#   ("flag", host, event, True or False)      a condition that is one country flag
#   ("planned", host, True or False)          outside the market economy
#   ("strike", host)                          a nuclear strike on its soil
#   ("world", event, True or False)           a condition that is one global flag
#   ("record_only", True or False)            the rule that holds prices to the record
SCHEDULE = [
    # The first eight looks only take stock (links.py, episodes.settle_weeks).
    (0, ("tier", "USA", "financial_crisis", "MEDIUM")),
    (0, ("flag", "ENG", "capital_controls", True)),
    (0, ("planned", "BRA", True)),
    # As a campaign begins: the economy seeds a country's crisis after the market's first look at it.
    (1, ("tier", "RAJ", "financial_crisis", "MEDIUM")),
    (3, ("flag", "SAF", "capital_controls", True)),
    (5, ("flag", "SAF", "capital_controls", False)),
    (6, ("strike", "JAP")),  # the signal is taken down all the same
    # News from the ninth look on. A crisis rising within one episode pays the difference at each tier.
    (8, ("index", "USA", 2, "412.5")),
    (8, ("index", "JAP", 2, "505")),
    (8, ("tier", "USA", "financial_crisis", "HIGH")),
    (9, ("tier", "USA", "financial_crisis", "EXTREME")),
    (10, ("tier", "USA", "financial_crisis", None)),
    (10, ("flag", "JAP", "peg_break", True)),
    (11, ("flag", "JAP", "peg_break", False)),
    # Money of a country without an exchange: only its currency falls. A flag that stays up is one break.
    (6, ("flag", "FRA", "peg_break", True)),              # while the market takes stock: no news
    (9, ("flag", "FRA", "peg_break", False)),
    (12, ("flag", "WGR", "peg_break", True)),
    (15, ("flag", "WGR", "peg_break", False)),
    (16, ("flag", "WGR", "peg_break", True)),
    (17, ("flag", "WGR", "peg_break", False)),
    (11, ("flag", "ENG", "capital_controls", False)),
    (12, ("flag", "ENG", "capital_controls", True)),
    (12, ("planned", "RAJ", True)),
    (13, ("planned", "RAJ", False)),
    (13, ("planned", "BRA", False)),  # it began outside: its exchange was never shut, so nothing reopens
    (14, ("strike", "USA")),
    (15, ("world", "first_nuclear_use", True)),
    (16, ("tier", "SAF", "collapse_spiral", "EXTREME")),  # above the table's one tier: pays as that tier
    (16, ("tier", "SAF", "capital_flight", "LOW")),       # below the table: nothing
    (17, ("tier", "USA", "financial_crisis", "MEDIUM")),  # the episode is not over: already paid
    (18, ("tier", "USA", "financial_crisis", None)),
    (19, ("tier", "SAF", "capital_flight", "HIGH")),
    (20, ("tier", "RAJ", "financial_crisis", "HIGH")),    # medium while the market took stock: the difference only
    (47, ("tier", "USA", "financial_crisis", "MEDIUM")),  # away for more than the gap: a new episode
    # The second and third yearly readings: the pace is the gap less the mean of the gaps before.
    (52, ("index", "USA", 3, "-150")),
    (52, ("index", "JAP", 3, "1700")),
    (52, ("index", "ENG", 2, "300")),
    (58, ("record_only", True)),
    (61, ("record_only", False)),
    (105, ("index", "USA", 4, "600")),
    (105, ("index", "JAP", 4, "-900")),
    (105, ("index", "ENG", 3, "320")),
]
# A year the record does not cover: the factor walks back to zero.
EARLY_STATE = {"factor": "0.05", "index": 5, "gaps": ["100", "200"]}
EARLY_SCHEDULE = [(0, ("index", "SAF", 6, "300"))]


# (label, the country that trades, the host of the listing, lots). England holds heavy capital controls from
# week 5 of the schedule to its end: a holder from abroad pays the extra charge on a sale, and only then.
FEE_SAMPLES = [("abroad_sells", "USA", "ENG", -1), ("abroad_buys", "USA", "ENG", 1),
               ("host_sells", "ENG", "ENG", -1), ("no_controls", "USA", "JAP", -1)]


def host_block(host, lines):
    return f"{host} = {{ " + " ".join(lines) + " }"


def change_lines(change, events):
    kind = change[0]
    if kind == "index":
        _, host, index, growth = change
        return [host_block(host, [f"set_variable = {{ cwic_gdp_year_index = {index} }}",
                                  f"set_variable = {{ CWIC_real_gdp_growth_yoy = {growth} }}"])]
    if kind == "tier":
        _, host, key, tier = change
        prefix = events[key]["condition"]
        lines = [f"clr_country_flag = {prefix}_{name}" for name in links.TIER_ORDER]
        if tier:
            lines.append(f"set_country_flag = {prefix}_{tier}")
        return [host_block(host, lines)]
    if kind == "flag":
        _, host, key, held = change
        return [host_block(host, [f"{'set' if held else 'clr'}_country_flag = {events[key]['condition']}"])]
    if kind == "planned":
        _, host, held = change
        return [host_block(host, [f"{'set' if held else 'clr'}_country_flag = {PLANNED_FLAG}"])]
    if kind == "strike":
        return [host_block(change[1], [f"set_country_flag = {SIGNAL_FLAG}"])]
    if kind == "world":
        _, key, held = change
        return [f"{'set' if held else 'clr'}_global_flag = {events[key]['condition']}"]
    if kind == "record_only":
        return [f"{'set' if change[1] else 'clr'}_global_flag = cwic_stock_historical_only"]
    raise ValueError(change)


def currency_countries(market):
    return [market.assets[key]["issuer"] for key in market.references() if "issuer" in market.assets[key]]


def reset_lines(hosts, events, issuers):
    """Every host, and every country whose money is quoted, as a campaign that has never been looked at."""
    lines = []
    for host in hosts:
        inner = [f"clr_country_flag = {flag}" for flag in (CLOSED_FLAG, SIGNAL_FLAG, PLANNED_FLAG)]
        inner += ["set_variable = { cwic_stock_links_looks = 0 }",
                  "clear_variable = cwic_stock_growth", "clear_array = cwic_stock_growth_gaps",
                  "set_variable = { cwic_gdp_year_index = 1 }", "set_variable = { CWIC_real_gdp_growth_yoy = 0 }"]
        for key, event in events.items():
            if event["scope"] != "host":
                continue
            if event["kind"] == "tiers":
                inner += [f"clr_country_flag = {event['condition']}_{name}" for name in links.TIER_ORDER]
                inner += [f"set_variable = {{ cwic_sl_paid_{key} = 0 }}", f"set_variable = {{ cwic_sl_seen_{key} = 0 }}"]
            elif event["kind"] == "edge":
                inner += [f"clr_country_flag = {event['condition']}", f"set_variable = {{ cwic_sl_was_{key} = 0 }}"]
            elif event["kind"] == "close":
                inner.append(f"set_variable = {{ cwic_sl_was_{key} = 0 }}")
        for idea in ("cwic_stock_market_tremor", "cwic_stock_financial_panic"):
            inner.append(f"if = {{ limit = {{ has_idea = {idea} }} remove_ideas = {idea} }}")
        lines.append(host_block(host, inner))
    for issuer in issuers:
        lines.append(host_block(issuer, [f"clr_country_flag = {events['peg_break']['condition']}",
                                         "set_variable = { cwic_stock_currency_looks = 0 }",
                                         "set_variable = { cwic_stock_currency_broke = 0 }"]))
    lines.append("clr_global_flag = cwic_stock_links_world_ready")
    for key, event in events.items():
        if event["scope"] == "world":
            lines += [f"clr_global_flag = {event['condition']}", f"set_variable = {{ global.cwic_sl_was_{key} = 0 }}"]
    return lines


def stretch_lines(start, weeks, schedule, events, year_loops):
    """Set each week's changes on its Monday, then step the days up to the next week with a change."""
    lines = []
    marks = sorted({week for week, _ in schedule} | {0, weeks})
    for week, following in zip(marks, marks[1:]):
        for at, change in schedule:
            if at == week:
                lines += change_lines(change, events)
        lines += year_loops(start + timedelta(weeks=week), start + timedelta(weeks=following, days=-1))
    return lines


def cases(year_loops, market):
    events = links.compiled_events(links.settings(market.catalog))
    hosts, issuers = market.hosts(), currency_countries(market)
    lines = [
        'log = "CWIC_FX;begin;J"',
        "set_global_flag = cwic_stock_links_fixture",
        "cwic_fx_reset = yes",
        *reset_lines(hosts, events, issuers),
        f"set_variable = {{ global.cwic_stock_fixed_seed = {SEED} }}",
        *stretch_lines(START, WEEKS, SCHEDULE, events, year_loops),
    ]
    for number, host in enumerate(hosts, 1):
        lines += [
            ("set_variable = { global.cwic_fx_v0 = 0 } set_variable = { global.cwic_fx_v1 = 0 } "
             "set_variable = { global.cwic_fx_v2 = 0 } set_variable = { global.cwic_fx_v3 = 0 }"),
            host_block(host, ["if = { limit = { has_idea = cwic_stock_market_tremor } set_variable = { global.cwic_fx_v0 = 1 } }",
                              "if = { limit = { has_idea = cwic_stock_financial_panic } set_variable = { global.cwic_fx_v1 = 1 } }",
                              f"if = {{ limit = {{ has_country_flag = {CLOSED_FLAG} }} set_variable = {{ global.cwic_fx_v2 = 1 }} }}",
                              "if = { limit = { exists = yes } set_variable = { global.cwic_fx_v3 = 1 } }"]),
            (f'log = "CWIC_FX;left;{number};[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|0];[?global.cwic_fx_v2|0];'
             '[?global.cwic_fx_v3|0]"'),
        ]
    for label, holder, host, lots in FEE_SAMPLES:
        slot = next(asset["slot"] for key, asset in market.assets.items() if market.host(key) == host)
        lines += [
            host_block(holder, [f"set_temp_variable = {{ cwic_stock_asset = {slot} }}",
                                f"set_temp_variable = {{ cwic_stock_order = {lots} }}",
                                "cwic_stock_read_fee = yes",
                                "set_variable = { global.cwic_fx_v0 = cwic_stock_fee_rate }"]),
            f'log = "CWIC_FX;sale_fee;{label};{slot};[?global.cwic_stock_day|0];[?global.cwic_fx_v0|5]"',
        ]
    state = EARLY_STATE
    lines += [
        "cwic_fx_reset = yes",
        *reset_lines(hosts, events, issuers),
        f"set_variable = {{ global.cwic_stock_fixed_seed = {SEED + 1} }}",
        host_block("SAF", [f"set_variable = {{ cwic_stock_growth = {state['factor']} }}",
                           "set_variable = { cwic_stock_growth_target = 0 }", "set_variable = { cwic_stock_growth_step = 0 }",
                           "set_variable = { cwic_stock_growth_weeks = 0 }",
                           f"set_variable = {{ cwic_stock_growth_index = {state['index']} }}",
                           "clear_array = cwic_stock_growth_gaps",
                           *(f"add_to_array = {{ cwic_stock_growth_gaps = {gap} }}" for gap in state["gaps"]),
                           f"set_variable = {{ cwic_gdp_year_index = {state['index']} }}"]),
        *stretch_lines(EARLY, EARLY_WEEKS, EARLY_SCHEDULE, events, year_loops),
        host_block("SAF", ["set_variable = { global.cwic_fx_v0 = cwic_stock_growth_gaps^num }"]),
        'log = "CWIC_FX;gaps;[?global.cwic_fx_v0|0]"',
        *reset_lines(hosts, events, issuers),
        "clr_global_flag = cwic_stock_links_fixture",
        'log = "CWIC_FX;end;J"',
    ]
    return lines


def apply(engine, change):
    kind = change[0]
    if kind == "world":
        engine.world[change[1]] = change[2]
    elif kind == "record_only":
        engine.wiggle = not change[1]
    else:
        shown = engine.economy.setdefault(change[1], {"year_index": 1, "growth": 0, "conditions": {}})
        if kind == "index":
            shown["year_index"], shown["growth"] = change[2], fp.raw(change[3])
        elif kind in ("tier", "flag"):
            shown["conditions"][change[2]] = change[3]
        elif kind == "planned":
            shown["conditions"]["leaves_market_economy"] = change[2]
        elif kind == "strike":
            shown["conditions"]["nuclear_strike"] = True


def replay(market, seed, start, weeks, schedule, prepare=None):
    engine = er.Engine(market, fixed_seed=seed)
    for host in engine.host_order:
        engine.economy[host] = {"year_index": 1, "growth": 0, "conditions": {}}
    if prepare:
        prepare(engine)
    marks = sorted({week for week, _ in schedule} | {0, weeks})
    for week, following in zip(marks, marks[1:]):
        for at, change in schedule:
            if at == week:
                apply(engine, change)
        engine.run(start + timedelta(weeks=week), start + timedelta(weeks=following, days=-1))
    return engine


def early_state(engine):
    growth = engine.links["SAF"].growth
    growth.update(factor=fp.raw(EARLY_STATE["factor"]), index=EARLY_STATE["index"],
                  gaps=[fp.raw(gap) for gap in EARLY_STATE["gaps"]])
    engine.economy["SAF"]["year_index"] = EARLY_STATE["index"]


# Which fields of a CWIC_LINK line are whole numbers (the rest are counts as logged).
WHOLE = {"growth": (0, 1, 2, 5), "event": (0, 1, 2, 6), "reach": (0, 1, 2, 4, 5), "world": (0, 1, 4),
         "currency": (0, 1, 3)}


def link_counts(entry):
    kind, *values = entry
    return kind, [value * ONE if index in WHOLE[kind] else value for index, value in enumerate(values)]


def expected(market):
    main = replay(market, SEED, START, WEEKS, SCHEDULE)
    early = replay(market, SEED + 1, EARLY, EARLY_WEEKS, EARLY_SCHEDULE, early_state)
    return main, early


def left_on_hosts(engine):
    """(tremor, panic, exchange closed) per host after the run, as the game's ideas and flag would stand."""
    hosts = engine.host_order
    tremor, panic = set(), set()
    for entry in engine.link_log:
        if entry[0] != "reach":
            continue
        _, _week, reached, _origin, _move, idea, affected = entry
        if not affected:
            continue
        if idea == 2:
            tremor.discard(reached)
            panic.add(reached)
        elif idea == 1 and reached not in panic:
            tremor.add(reached)
    return [[int(number in tremor), int(number in panic), int(engine.links[host].closed)]
            for number, host in enumerate(hosts, 1)]


def check(market, lines, report):
    from fixture import compare_weeks

    main, early = expected(market)
    reference = [link_counts(entry) for entry in main.link_log + early.link_log]
    logged = [(fields[1], [fp.raw(value) for value in fields[2:]]) for fields in lines if fields[0] == "CWIC_LINK"]
    wrong = next(((a, b) for a, b in zip(logged, reference) if a != b), None)
    detail = f"{len(logged)} lines against {len(reference)}"
    if wrong:
        detail += f"; first difference: game {wrong[0]} reference {wrong[1]}"
    report.add("links: every growth, event, reach, world and currency line equals the reference",
               logged and len(logged) == len(reference) and not wrong, detail)
    kinds = {kind: sum(1 for name, _ in reference if name == kind) for kind in WHOLE}
    report.add("links: the schedule exercises every kind of line", all(kinds.values()), str(kinds))
    compare_weeks(lines, main.records + early.records, "links: every weekly close equals the reference", report)
    moved = [record for record in main.records if record.week >= er.week_of(START) + 53]
    report.add("links: the growth factor is in the prices", any(asset.growth for asset in main.assets) and bool(moved),
               "factors at the end " + ",".join(fp.show(asset.growth, 5) for asset in main.assets))
    left = [[int(value) for value in fields[3:7]] for fields in lines if fields[:2] == ["CWIC_FX", "left"]]
    # A host that is not on the map takes no idea (the fourth figure is whether it exists).
    want = [[tremor * there[3], panic * there[3], closed, there[3]]
            for (tremor, panic, closed), there in zip(left_on_hosts(main), left)]
    report.add("links: ideas and closed exchanges left on the hosts", left == want, f"game {left} reference {want}")
    names = {asset["slot"]: key for key, asset in market.assets.items()}
    controls = {host: bool(shown["conditions"].get("capital_controls")) for host, shown in main.economy.items()}
    fees, wrong = [fields for fields in lines if fields[:2] == ["CWIC_FX", "sale_fee"]], []
    for fields, (label, holder, host, lots) in zip(fees, FEE_SAMPLES):
        key = names[int(fields[3])]
        want = er.fee_rate(market, key, int(fields[4]), lots > 0, controlled=controls[host] and holder != host)
        if fields[2] != label or market.host(key) != host or fp.raw(fields[5]) != want:
            wrong.append(f"{label}: game {fields[5]} reference {fp.show(want, 5)}")
    surcharge = links.controlled_sale_fee(links.settings(market.catalog))
    plain = er.fee_rate(market, names[int(fees[0][3])], int(fees[0][4]), False) if fees else 0
    report.add("links: a holder from abroad pays the capital-controls charge on a sale, and nobody else",
               len(fees) == len(FEE_SAMPLES) and not wrong and fp.raw(fees[0][5]) == plain + surcharge,
               "; ".join(wrong) or ", ".join(f"{fields[2]} {fields[5]}" for fields in fees))
    gaps = [fields[2] for fields in lines if fields[:2] == ["CWIC_FX", "gaps"]]
    report.add("links: a year without a figure leaves no gap behind", gaps == [str(len(EARLY_STATE["gaps"]))], str(gaps))
