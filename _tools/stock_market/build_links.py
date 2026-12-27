"""Compile the links between the market and the economy (links.py) into game script.

Writes, under Cold War Iron Curtain/common:
  scripted_effects/CWIC_Stock_Market_Link_Tables.txt  every size, table and condition of the weekly pass
  ideas/CWIC_Stock_Market_Ideas.txt                   what a spreading fall does to a host it reaches
The steps that use them are hand-written in scripted_effects/CWIC_Stock_Market_Links.txt, whose twin is
links.HostLinks and engine_reference.Engine.hosts_week. Nothing in the two generated files is edited by hand.
"""
import zlib

import fixedpoint as fp
import links

TABLES = "common/scripted_effects/CWIC_Stock_Market_Link_Tables.txt"
IDEAS = "common/ideas/CWIC_Stock_Market_Ideas.txt"
PER_LINE = 8
SIGNAL_FLAG = "cwic_stock_nuclear_strike"  # raised by on_nuke_drop (CWIC_Stock_Market_on_actions.txt)
CLOSED_FLAG = "cwic_stock_exchange_closed"  # read by cwic_stock_venue_open


def literal(count):
    """A count of 0.00001 as a script number with no more than five decimals."""
    text = fp.show(count, 5).rstrip("0").rstrip(".")
    if not fp.decimals_ok(text) or fp.raw(text) != count:
        raise ValueError(f"{count} cannot be written exactly in script.")
    return text


def temp(name, count):
    return f"set_temp_variable = {{ cwic_sl_{name} = {literal(count)} }}"


def move_lines(move, number, spreads):
    temporary, lasting, size = move
    return [temp("temporary", temporary), temp("lasting", lasting), temp("size", size),
            temp("event", number * fp.SCALE), temp("spreads", int(spreads) * fp.SCALE), "cwic_stock_links_strike = yes"]


def record_table(market, hosts):
    """Per host the growth of every year from links.FIRST_YEAR to the last year anyone has, as counts."""
    last = max(year for _, year in market.host_growth)
    table = {}
    for host in hosts:
        record = links.growth_record(market, host)
        table[host] = [record.get(year, links.NO_FIGURE) for year in range(links.FIRST_YEAR, last + 1)]
    return table


def tier_check(key, event):
    prefix = event["condition"]
    lines = [f"cwic_stock_links_check_{key} = {{", "\tset_temp_variable = { cwic_sl_reached = 0 }"]
    branch = "if"
    for rank in range(len(links.TIER_ORDER), event["ranks"][0] - 1, -1):
        reached = max(r for r in event["ranks"] if r <= rank)
        lines.append(f"\t{branch} = {{ limit = {{ has_country_flag = {prefix}_{links.TIER_ORDER[rank - 1]} }} "
                     f"set_temp_variable = {{ cwic_sl_reached = {reached} }} }}")
        branch = "else_if"
    lines += [
        f"\tset_temp_variable = {{ cwic_sl_paid = cwic_sl_paid_{key} }}",
        f"\tset_temp_variable = {{ cwic_sl_seen = cwic_sl_seen_{key} }}",
        "\tcwic_stock_links_episode = yes",
        "\tif = {",
        "\t\tlimit = { check_variable = { cwic_sl_owed = 1 } }",
    ]
    branch = "if"
    for (paid, reached), move in event["steps"].items():
        temporary, lasting, size = move
        lines.append(f"\t\t{branch} = {{ limit = {{ check_variable = {{ cwic_sl_paid = {paid} }} "
                     f"check_variable = {{ cwic_sl_reached = {reached} }} }} "
                     f"{temp('temporary', temporary)} {temp('lasting', lasting)} {temp('size', size)} }}")
        branch = "else_if"
    lines += [
        "\t\t" + temp("event", event["number"] * fp.SCALE),
        "\t\t" + temp("spreads", int(event["spreads"]) * fp.SCALE),
        "\t\tcwic_stock_links_strike = yes",
        "\t\tset_temp_variable = { cwic_sl_paid = cwic_sl_reached }",
        "\t}",
        f"\tset_variable = {{ cwic_sl_paid_{key} = cwic_sl_paid }}",
        f"\tset_variable = {{ cwic_sl_seen_{key} = cwic_sl_seen }}",
        "}",
    ]
    return lines


def edge_check(key, event):
    return [
        f"cwic_stock_links_check_{key} = {{",
        "\tset_temp_variable = { cwic_sl_now = 0 }",
        f"\tif = {{ limit = {{ has_country_flag = {event['condition']} }} set_temp_variable = {{ cwic_sl_now = 1 }} }}",
        "\tif = {",
        f"\t\tlimit = {{ check_variable = {{ cwic_sl_now = 1 }} check_variable = {{ cwic_sl_was_{key} = 0 }} }}",
        *("\t\t" + line for line in move_lines(event["move"], event["number"], event["spreads"])),
        "\t}",
        f"\tset_variable = {{ cwic_sl_was_{key} = cwic_sl_now }}",
        "}",
    ]


def signal_check(key, event):
    return [
        f"cwic_stock_links_check_{key} = {{",
        "\tif = {",
        f"\t\tlimit = {{ has_country_flag = {SIGNAL_FLAG} }}",
        f"\t\tclr_country_flag = {SIGNAL_FLAG}",
        *("\t\t" + line for line in move_lines(event["move"], event["number"], event["spreads"])),
        "\t}",
        "}",
    ]


def close_check(key, event):
    return [
        f"cwic_stock_links_check_{key} = {{",
        "\tset_temp_variable = { cwic_sl_now = 1 }",
        "\tif = { limit = { cwic_stock_links_market_economy = yes } set_temp_variable = { cwic_sl_now = 0 } }",
        "\t# A host that begins outside the market economy keeps the exchange it had in history.",
        "\tif = {",
        "\t\tlimit = { check_variable = { cwic_sl_first = 0 } }",
        "\t\tif = {",
        f"\t\t\tlimit = {{ check_variable = {{ cwic_sl_now = 1 }} check_variable = {{ cwic_sl_was_{key} = 0 }} }}",
        f"\t\t\tset_country_flag = {CLOSED_FLAG}",
        *("\t\t\t" + line for line in move_lines((0, 0, event["spread_size"]), event["number"], event["spreads"])),
        "\t\t}",
        "\t\telse_if = {",
        f"\t\t\tlimit = {{ check_variable = {{ cwic_sl_now = 0 }} has_country_flag = {CLOSED_FLAG} }}",
        f"\t\t\tclr_country_flag = {CLOSED_FLAG}",
        *("\t\t\t" + line for line in move_lines(event["reopen"], event["number"] + 100, False)),
        "\t\t}",
        "\t}",
        f"\tset_variable = {{ cwic_sl_was_{key} = cwic_sl_now }}",
        "}",
    ]


def world_check(events):
    lines = [
        "# News that belongs to no host. The first look only takes stock.",
        "cwic_stock_links_check_world = {",
        "\tset_temp_variable = { cwic_sl_first = 1 }",
        "\tif = { limit = { has_global_flag = cwic_stock_links_world_ready } set_temp_variable = { cwic_sl_first = 0 } }",
        "\tset_global_flag = cwic_stock_links_world_ready",
    ]
    for key, event in events.items():
        if event["scope"] != "world":
            continue
        temporary, lasting, _size = event["move"]
        lines += [
            "\tset_temp_variable = { cwic_sl_now = 0 }",
            f"\tif = {{ limit = {{ has_global_flag = {event['condition']} }} set_temp_variable = {{ cwic_sl_now = 1 }} }}",
            "\tif = {",
            "\t\tlimit = {",
            "\t\t\tcheck_variable = { cwic_sl_now = 1 }",
            f"\t\t\tcheck_variable = {{ global.cwic_sl_was_{key} = 0 }}",
            "\t\t\tcheck_variable = { cwic_sl_first = 0 }",
            "\t\t}",
            f"\t\tset_temp_variable = {{ cwic_stock_api_temporary_change = {literal(temporary)} }}",
            f"\t\tset_temp_variable = {{ cwic_stock_api_lasting_change = {literal(lasting)} }}",
            "\t\tcwic_stock_api_shock_global = yes",
            f"\t\tset_variable = {{ global.cwic_sl_log_0 = {event['number']} }}",
            f"\t\tset_variable = {{ global.cwic_sl_log_1 = {literal(temporary)} }}",
            f"\t\tset_variable = {{ global.cwic_sl_log_2 = {literal(lasting)} }}",
            "\t\tset_variable = { global.cwic_sl_log_3 = cwic_stock_api_affected }",
            ('\t\tlog = "CWIC_LINK;world;[?global.cwic_stock_week|0];[?global.cwic_sl_log_0|0];[?global.cwic_sl_log_1|5];'
             '[?global.cwic_sl_log_2|5];[?global.cwic_sl_log_3|0]"'),
            "\t}",
            f"\tset_variable = {{ global.cwic_sl_was_{key} = cwic_sl_now }}",
        ]
    return lines + ["}"]


def render_tables(market):
    config = links.settings(market.catalog)
    events = links.compiled_events(config)
    hosts = market.hosts()
    betas = links.compiled_betas(market, hosts, config)
    records = record_table(market, hosts)
    growth, contagion = config["growth"], config["contagion"]
    stamp = zlib.crc32(repr(sorted(records.items())).encode("ascii")) % 1000000 + 1
    constants = [
        ("gain", fp.divide(fp.raw(growth["gain"]), fp.raw(links.GROWTH_UNITS_PER_ONE))),
        ("cap", fp.raw(growth["cap"])),
        ("walk_weeks", growth["walk_weeks"] * fp.SCALE),
        ("memory_years", growth["memory_years"] * fp.SCALE),
        ("gap_weeks", config["episodes"]["gap_weeks"] * fp.SCALE),
        ("settle_weeks", config["episodes"]["settle_weeks"] * fp.SCALE),
        ("tremor_at", links.count(contagion["tremor_at"])),
        ("panic_at", links.count(contagion["panic_at"])),
        ("currency_break", links.CurrencyLook(config).change),
        ("no_figure", links.NO_FIGURE),
        ("first_year_day", links.FIRST_YEAR_DAY * fp.SCALE),
    ]
    lines = [
        f"# Generated by _tools/stock_market/build_links.py (pack {market.catalog['version']}).",
        "# The sizes, tables and conditions of the market's weekly look at the economy. The steps that use them",
        "# are in CWIC_Stock_Market_Links.txt. Every size is a design value of _tools/stock_market/links.py.",
        "",
        "cwic_stock_links_constants = {",
        *("\t" + temp(name, value) for name, value in constants),
        "}",
        "",
        f"# The host's real growth in history, percent x 100 (375 is 3.75 percent), one figure a year from {links.FIRST_YEAR}:",
        "# what the campaign's own growth is set against. Kept on the country; refilled when the table changes.",
        f"# {literal(links.NO_FIGURE)} marks a year without a figure. Source: {market.catalog['sources']['maddison-2023']['title']}.",
        "cwic_stock_links_load_host = {",
        "\tif = {",
        f"\t\tlimit = {{ NOT = {{ check_variable = {{ cwic_stock_links_stamp = {stamp} }} }} }}",
        "\t\tclear_array = cwic_stock_hist_growth",
    ]
    branch = "if"
    for host in hosts:
        lines += [f"\t\t{branch} = {{", f"\t\t\tlimit = {{ tag = {host} }}"]
        values = records[host]
        for start in range(0, len(values), PER_LINE):
            lines.append("\t\t\t" + " ".join(f"add_to_array = {{ cwic_stock_hist_growth = {literal(value)} }}"
                                             for value in values[start:start + PER_LINE]))
        lines.append("\t\t}")
        branch = "else_if"
    lines += [
        f"\t\tset_variable = {{ cwic_stock_links_stamp = {stamp} }}",
        "\t}",
        "}",
        "",
        "# Every exchange host in turn, in the order of its first listing.",
        "cwic_stock_links_every_host = {",
        *(f"\t{host} = {{ set_temp_variable = {{ cwic_sl_host = {number} }} cwic_stock_host_week = yes }}"
          for number, host in enumerate(hosts, 1)),
        "}",
        "",
        "# Every currency the pack quotes, by its public number, at the country that issues it.",
        "cwic_stock_links_every_currency = {",
        *(f"\t{asset['issuer']} = {{ set_temp_variable = {{ cwic_sl_currency = {asset['slot'] + 1} }} cwic_stock_links_currency = yes }}"
          for asset in (market.assets[key] for key in market.references()) if "issuer" in asset),
        "}",
        "",
        "# One host's conditions, in table order. A condition strikes in the week it first holds; a tiered one pays",
        "# the difference when it rises within one episode.",
        "cwic_stock_links_check_host = {",
        *(f"\tcwic_stock_links_check_{key} = yes" for key, event in events.items() if event["scope"] == "host"),
        "}",
    ]
    for key, event in events.items():
        if event["scope"] != "host":
            continue
        check = {"tiers": tier_check, "edge": edge_check, "signal": signal_check, "close": close_check}[event["kind"]]
        lines += ["", *check(key, event)]
    lines += ["", *world_check(events), "",
              "# How much of a move at the host numbered cwic_sl_host each other host shares: the slope of its exchange's",
              "# monthly changes on the origin's over the months both have a published figure, kept between 0 and 1.",
              "cwic_stock_links_spread = {"]
    branch = "if"
    for number, origin in enumerate(hosts, 1):
        reached = [(index, host) for index, host in enumerate(hosts, 1) if (host, origin) in betas]
        if not reached:
            continue
        lines += [f"\t{branch} = {{ # from {origin}", f"\t\tlimit = {{ check_variable = {{ cwic_sl_host = {number} }} }}"]
        for index, host in reached:
            lines.append(f"\t\t{host} = {{ {temp('beta', betas[(host, origin)])} {temp('reached_host', index * fp.SCALE)} "
                         f"{temp('origin', number * fp.SCALE)} cwic_stock_links_reach = yes }}")
        lines.append("\t}")
        branch = "else_if"
    lines += [
        "}",
        "",
        "# What a spreading fall leaves at a host it reaches (cwic_sl_idea: 1 tremor, 2 panic). The stronger replaces",
        "# the weaker; a panic costs credit progress once, not again while it lasts.",
        "cwic_stock_links_penalty = {",
        "\tif = {",
        "\t\tlimit = { check_variable = { cwic_sl_idea = 2 } }",
        "\t\tif = { limit = { has_idea = cwic_stock_market_tremor } remove_ideas = cwic_stock_market_tremor }",
        "\t\tif = { limit = { has_idea = cwic_stock_financial_panic } remove_ideas = cwic_stock_financial_panic }",
        "\t\telse = {",
        f"\t\t\tset_temp_variable = {{ Credit_Progress_Adjuster = {contagion['panic_credit_progress']} }}",
        "\t\t\tdecrease_credit_rating_progress = yes",
        "\t\t}",
        f"\t\tadd_timed_idea = {{ idea = cwic_stock_financial_panic days = {contagion['panic_days']} }}",
        "\t}",
        "\telse_if = {",
        "\t\tlimit = { check_variable = { cwic_sl_idea = 1 } NOT = { has_idea = cwic_stock_financial_panic } }",
        "\t\tif = { limit = { has_idea = cwic_stock_market_tremor } remove_ideas = cwic_stock_market_tremor }",
        f"\t\tadd_timed_idea = {{ idea = cwic_stock_market_tremor days = {contagion['tremor_days']} }}",
        "\t}",
        "}",
    ]
    return "\n".join([*lines, ""])


def render_ideas(market):
    contagion = links.settings(market.catalog)["contagion"]
    lines = [
        f"# Generated by _tools/stock_market/build_links.py (pack {market.catalog['version']}).",
        "# What a crash abroad leaves at a host whose exchange it reaches. Given and taken away by",
        "# cwic_stock_links_penalty (CWIC_Stock_Market_Link_Tables.txt); never by the host of the crash itself.",
        "ideas = {",
        "\tcountry = {",
    ]
    for name, key in (("cwic_stock_market_tremor", "tremor_modifiers"), ("cwic_stock_financial_panic", "panic_modifiers")):
        lines += [
            f"\t\t{name} = {{",
            "\t\t\tpicture = generic_economic_crisis",
            "\t\t\tallowed = { always = no }",
            "\t\t\tremoval_cost = -1",
            "\t\t\tmodifier = {",
            *(f"\t\t\t\t{modifier} = {value}" for modifier, value in contagion[key].items()),
            "\t\t\t}",
            "\t\t}",
        ]
    return "\n".join([*lines, "\t}", "}", ""])


def render_links(market, mod):
    return [(mod / TABLES, render_tables(market).encode("utf-8")), (mod / IDEAS, render_ideas(market).encode("utf-8"))]
