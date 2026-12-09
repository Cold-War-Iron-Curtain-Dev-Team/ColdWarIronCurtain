"""An in-game test of the price engine and the order book against the Python reference.

  py -3.9 _tools/stock_market/fixture.py write <folder>   writes a small test mod there
  py -3.9 _tools/stock_market/fixture.py check <game.log> compares what the game logged
  py -3.9 _tools/stock_market/fixture.py preview <folder> [--weeks 26]
                                                          writes a mod that opens the Markets tab

Load the test mod after Cold War Iron Curtain and start a 1949 game as the United
States. On the first day with an economy the fixture, in one go:
  A. places a fixed list of orders at fixed prices (commission, carried remainder, caps, queue);
  B. turns the market into a first-engine campaign and migrates it;
  C. steps the market through every day from 23 May 1949 to the end of 1991 with fixed seeds,
     with a default, a world war and a spell of record-only prices on the way;
  D. opens a market on 1 January 1980;
  E. lets an AI government trade once with every capped asset full and once with room.
The game logs each result; `check` replays the same steps in engine_reference.py and
compares every number. The run changes the campaign beyond use: throw it away.

The preview mod is for a screenshot of the Markets tab in a real campaign: the United
States buys a few lots at the first session, and after the given number of weeks the
debug event opens the tab and the log says CWIC_FX;preview_open. From then on the log says
CWIC_FX;tab_fresh once a day, when the open tab's snapshot is on the day's market day: the hour
of that line should be the hour of the market pulse. Load one or the other.
"""

import argparse
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import engine_reference as er
import fixedpoint as fp
from history_path import game_day, week_of
from market_data import MarketData, iso_date

ONE = fp.SCALE
PLAYER = "USA"
START_CASH = "50"  # billions
RUN_START, RUN_END = date(1949, 5, 23), date(1991, 12, 31)
RUN_SEED, MIGRATION_SEED, LATE_SEED = 12345, 777, 4242
MIGRATION_DAY, MIGRATION_END = date(1960, 1, 2), date(1960, 3, 5)  # a Saturday, then nine weeks
LATE_START, LATE_END = date(1980, 1, 1), date(1980, 1, 5)
LEGACY_LOTS = {0: 2, 2: 1}
OVER_ANY_CAP = "90000000"  # millions
PREVIEW_ORDERS = [(0, 12), (2, 4), (3, 6)]  # lots of New York, IBM and London
PREVIEW_FRESH_DAYS = 5  # days of CWIC_FX;tab_fresh lines before CWIC_FX;tab_fresh_done
AI_TRADER = "CAN"
AI_QUOTES = ["100.123", "80.456", "50.789", "101.234", "99.876", "102.345", "88.888"]

# Part C: what happens on the way. Mondays, so the week's step sees them.
SWITCHES = [
    (date(1955, 3, 7), "JAP = { set_country_flag = CWIC_DEFAULTED }", ("shock", "JAP", "default")),
    (date(1956, 1, 2), "JAP = { clr_country_flag = CWIC_DEFAULTED }", None),
    (date(1962, 10, 22), "set_global_flag = WW3_Started", ("shock", None, "world_war")),
    (date(1963, 1, 7), "clr_global_flag = WW3_Started", None),
    (date(1970, 6, 1), "ENG = { set_country_flag = CWIC_DEFAULTED } set_global_flag = WW3_Started",
     ("shocks", [("ENG", "default"), (None, "world_war")])),
    (date(1971, 1, 4), "ENG = { clr_country_flag = CWIC_DEFAULTED } clr_global_flag = WW3_Started", None),
    (date(1985, 1, 7), "set_global_flag = cwic_stock_historical_only", ("wiggle", False)),
    (date(1986, 1, 6), "clr_global_flag = cwic_stock_historical_only", ("wiggle", True)),
]

# Part A: the orders. ("price", slot, text) sets a quote; ("order", label, slot, lots) trades at it.
ORDERS = [
    ("price", 0, "100.123"), ("order", "buy5", 0, 5),
    ("price", 0, "110.5"), ("order", "sell2", 0, -2),
    ("price", 2, "49.999"), ("order", "buy25", 2, 25),
    ("price", 4, "100"), ("price", 5, "100"),
    ("order", "sell_more_than_held", 4, -99),
    ("queue", "weekend_buy3", 3, 3, "101.56"),
    ("loop", 50, "97.531", "0.917", "0.333"),
    ("order", "sell_rest_nyse", 0, -3),
    ("default", True), ("order", "buy_in_default", 0, 1), ("order", "sell_in_default", 2, -1), ("default", False),
    ("lots_out", 0, "float"), ("order", "buy_over_asset_cap", 0, 1), ("lots_out", 0, 0),
    ("cost_total", "add"), ("order", "buy_over_gdp_cap", 5, 1), ("order", "sell_over_gdp_cap", 2, -4),
    ("cost_total", "subtract"),
    ("order", "buy_huge", 5, 900),
    ("cash", "0.05"), ("order", "buy_without_cash", 5, 1),
    ("cash", "0"), ("order", "buy_with_no_cash", 5, 1),
    ("cash", START_CASH),
]
FEE_PROBES = [(0, "1949-05-23"), (0, "1975-04-30"), (0, "1975-05-01"), (3, "1973-12-31"), (3, "1974-01-01"),
              (3, "1984-01-01"), (3, "1986-01-01"), (1, "1980-01-01"), (6, "1991-12-31")]


def slot_names(market):
    return [key for _, key in sorted((definition["slot"], key) for key, definition in market.assets.items())]


def host_slots(market, host):
    names = slot_names(market)
    result = []
    for slot, key in enumerate(names):
        listing = next(row for row in market.catalog["listings"] if row["asset"] == key)
        if market.catalog["venues"][listing["venue"]]["host"] == host:
            result.append(slot)
    return result


def loop_price(index, start, step, extra="0"):
    return fp.add(fp.add(fp.multiply(index * ONE, fp.raw(step)), fp.raw(start)), fp.raw(extra))


def legacy_quotes(market):
    """Whole-number quotes, as the first engine kept them, a good way off the record."""
    week = week_of(MIGRATION_DAY)
    quotes = []
    for slot, key in enumerate(slot_names(market)):
        level = market.path(key).level(week) / ONE
        quotes.append(max(5, round(level * (1.25 if slot % 2 == 0 else 0.8))))
    return quotes


# --- The test mod ------------------------------------------------------------------

def order_lines(label, slot, lots):
    return [
        f"\t# {label}",
        f"\tset_temp_variable = {{ cwic_stock_asset = {slot} }}",
        f"\tset_temp_variable = {{ cwic_stock_order = {lots} }}",
        "\tcwic_stock_execute_order = yes",
        "\tcwic_fx_log_order = yes",
    ]


def part_a(market):
    lines = [
        'log = "CWIC_FX;begin;A"',
        f"set_variable = {{ currentMoney = {START_CASH} }}",
        "set_variable = { global.cwic_fx_v1 = grossdomesticproduct }",
        "set_variable = { global.cwic_fx_v2 = currentDebt }",
        "set_variable = { global.cwic_fx_v3 = debtTotalsArray^num }",
        'log = "CWIC_FX;economy;[?global.cwic_stock_day|0];[?global.cwic_fx_v1|5];[?global.cwic_fx_v2|5];[?global.cwic_fx_v3|0]"',
    ]
    for step in ORDERS:
        kind = step[0]
        if kind == "price":
            lines.append(f"set_variable = {{ global.cwic_stock_quote^{step[1]} = {step[2]} }}")
        elif kind == "order":
            lines.extend(line[1:] for line in order_lines(step[1], step[2], step[3]))
        elif kind == "queue":
            _, label, slot, lots, price = step
            lines.extend([
                f"# {label}: queued at a weekend, settled at the next opening",
                f"set_variable = {{ global.cwic_stock_quote^{slot} = {price} }}",
                "set_variable = { global.cwic_fx_weekday = global.cwic_stock_weekday }",
                "set_variable = { global.cwic_stock_weekday = 5 }",
                f"set_temp_variable = {{ cwic_stock_asset = {slot} }}",
                f"set_temp_variable = {{ cwic_stock_order = {lots} }}",
                "cwic_stock_submit_order = yes",
                f"set_variable = {{ global.cwic_fx_v1 = cwic_stock_pending^{slot} }}",
                f"set_variable = {{ global.cwic_fx_v2 = cwic_stock_lots^{slot} }}",
                "set_variable = { global.cwic_fx_v3 = 0 }",
                "if = { limit = { has_country_flag = cwic_stock_pending_orders } set_variable = { global.cwic_fx_v3 = 1 } }",
                'log = "CWIC_FX;queued;[?global.cwic_fx_v1|0];[?global.cwic_fx_v2|0];[?global.cwic_fx_v3|0]"',
                "set_variable = { global.cwic_stock_weekday = 0 }",
                "cwic_stock_settle_weekend_orders = yes",
                "set_variable = { global.cwic_stock_weekday = global.cwic_fx_weekday }",
                f"set_temp_variable = {{ cwic_stock_asset = {slot} }}",
                "cwic_fx_log_order = yes",
            ])
        elif kind == "loop":
            _, count, start, pace, extra = step
            lines.extend([
                "# Fifty round trips at changing prices: cash, carry and cost must stay exact.",
                "for_loop_effect = {",
                f"\tend = {count}",
                "\tvalue = cwic_fx_i",
                f"\tset_variable = {{ global.cwic_stock_quote^0 = {{ value = cwic_fx_i multiply = {pace} add = {start} }} }}",
                *order_lines("round trip, buy", 0, 1),
                f"\tset_variable = {{ global.cwic_stock_quote^0 = {{ value = cwic_fx_i multiply = {pace} add = {start} add = {extra} }} }}",
                *order_lines("round trip, sell", 0, -1),
                "}",
            ])
        elif kind == "default":
            lines.append(("set_country_flag" if step[1] else "clr_country_flag") + " = CWIC_DEFAULTED")
        elif kind == "lots_out":
            value = er.float_lots(market, slot_names(market)[step[1]]) if step[2] == "float" else step[2]
            lines.append(f"set_variable = {{ global.cwic_stock_lots_out^{step[1]} = {value} }}")
        elif kind == "cost_total":
            # Holdings far beyond any cap, for two orders, then the books as they were.
            effect = "add_to_variable" if step[1] == "add" else "subtract_from_variable"
            lines.append(f"{effect} = {{ cwic_stock_cost_total = {OVER_ANY_CAP} }}")
        elif kind == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
    lines.extend([
        "set_variable = { global.cwic_fx_v1 = currentDebt }",
        "set_variable = { global.cwic_fx_v2 = debtTotalsArray^num }",
        'log = "CWIC_FX;no_loan;[?global.cwic_fx_v1|5];[?global.cwic_fx_v2|0]"',
    ])
    for slot, day in FEE_PROBES:
        lines.extend([
            f"set_temp_variable = {{ cwic_stock_asset = {slot} }}",
            "set_variable = { global.cwic_fx_day = global.cwic_stock_day }",
            f"set_variable = {{ global.cwic_stock_day = {game_day(iso_date(day))} }}",
            "cwic_stock_read_fee = yes",
            "set_variable = { global.cwic_stock_day = global.cwic_fx_day }",
            "set_variable = { global.cwic_fx_v1 = cwic_stock_fee_rate }",
            f'log = "CWIC_FX;fee;{slot};{day};[?global.cwic_fx_v1|5]"',
        ])
    lines.append('log = "CWIC_FX;end;A"')
    return lines


def part_e(market):
    """An AI government trades through cwic_stock_ai_trade: refused while every capped asset is full,
    then filled, with the commission, when there is room."""
    names = slot_names(market)
    capped = [slot for slot, key in enumerate(names) if er.float_lots(market, key) is not None]
    lines = [
        "# E. An AI government: the same commission and the same caps.",
        'log = "CWIC_FX;begin;E"',
        "cwic_fx_reset = yes",
        f"set_variable = {{ global.cwic_stock_day = {game_day(RUN_START)} }}",
        "set_variable = { global.cwic_stock_weekday = 0 }",
        f"{AI_TRADER} = {{",
        f"\tset_variable = {{ currentMoney = {START_CASH} }}",
        "\tset_variable = { display_balance = 1 }",
        "\tset_variable = { global.cwic_fx_v1 = THIS.id }",
        "\tset_variable = { global.cwic_fx_v2 = grossdomesticproduct }",
        f'\tlog = "CWIC_FX;ai_country;{AI_TRADER};[?global.cwic_fx_v1|5];[?global.cwic_fx_v2|5]"',
        "\t# Every capped asset is full and nothing else is quoted: the order is refused.",
    ]
    for slot in capped:
        lines.append(f"\tset_variable = {{ global.cwic_stock_quote^{slot} = {AI_QUOTES[slot]} }}")
        lines.append(f"\tset_variable = {{ global.cwic_stock_lots_out^{slot} = {er.float_lots(market, names[slot])} }}")
    lines.extend([
        "\tset_variable = { global.cwic_fx_call = 1 }",
        "\tcwic_stock_ai_trade = yes",
        "\tcwic_fx_log_ai = yes",
        "\t# Room on every asset: one lot is bought, and the commission is paid.",
    ])
    for slot in range(len(names)):
        lines.append(f"\tset_variable = {{ global.cwic_stock_quote^{slot} = {AI_QUOTES[slot]} }}")
        lines.append(f"\tset_variable = {{ global.cwic_stock_lots_out^{slot} = 0 }}")
    lines.extend([
        "\tset_variable = { global.cwic_fx_call = 2 }",
        "\tcwic_stock_ai_trade = yes",
        "\tcwic_fx_log_ai = yes",
        "}",
        "cwic_fx_reset = yes",
        'log = "CWIC_FX;end;E"',
    ])
    return lines


def state_log(tag):
    """Lines that log the engine state of every slot."""
    return [
        "for_loop_effect = {",
        "\tend = global.cwic_stock_quote^num",
        "\tvalue = cwic_fx_s",
        "\tset_variable = { global.cwic_fx_v0 = cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v1 = global.cwic_stock_quote^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v2 = global.cwic_stock_level^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v3 = global.cwic_stock_alt_t^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v4 = global.cwic_stock_alt_p^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v5 = global.cwic_stock_dev^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v6 = global.cwic_stock_rng_a^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v7 = global.cwic_stock_rng_b^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v8 = global.cwic_stock_rng_d^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v9 = global.cwic_stock_lots_out^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v10 = global.cwic_stock_open_quote^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v11 = global.cwic_stock_target_close^cwic_fx_s }",
        "\tset_variable = { global.cwic_fx_v12 = global.cwic_stock_prior_close^cwic_fx_s }",
        f'\tlog = "CWIC_FX;{tag};[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|3];[?global.cwic_fx_v2|5];[?global.cwic_fx_v3|5];'
        "[?global.cwic_fx_v4|5];[?global.cwic_fx_v5|5];[?global.cwic_fx_v6|0];[?global.cwic_fx_v7|0];[?global.cwic_fx_v8|0];"
        '[?global.cwic_fx_v9|0];[?global.cwic_fx_v10|3];[?global.cwic_fx_v11|3];[?global.cwic_fx_v12|3]"',
        "}",
    ]


def year_loops(start, end):
    """One loop per calendar year over the game's 365 days; the game has no 29 February."""
    lines = []
    for year in range(start.year, end.year + 1):
        first = max(start, date(year, 1, 1))
        last = min(end, date(year, 12, 31))
        leap = date(year, 12, 31).timetuple().tm_yday == 366

        def index(day):
            number = day.timetuple().tm_yday - 1
            return number - 1 if leap and number > 59 else number

        lines.extend([
            f"set_temp_variable = {{ cwic_fx_first = {game_day(date(year, 1, 1))} }}",
            f"set_temp_variable = {{ cwic_fx_leap = {int(leap)} }}",
            f"for_loop_effect = {{ start = {index(first)} end = {index(last) + 1} value = cwic_fx_d cwic_fx_step_day = yes }}",
        ])
    return lines


def render(market):
    quotes = legacy_quotes(market)
    effects = [
        "# Generated by _tools/stock_market/fixture.py. A test fixture: not part of the mod.",
        "cwic_fx_run = {",
        "\tset_global_flag = cwic_stock_ai_paused",
        *("\t" + line for line in part_a(market)),
        "",
        "\t# B. A campaign of the first engine, migrated.",
        '\tlog = "CWIC_FX;begin;B"',
        "\tcwic_fx_reset = yes",
        f"\tset_variable = {{ global.cwic_stock_fixed_seed = {MIGRATION_SEED} }}",
        "\tset_variable = { global.cwic_stock_engine = 0 }",
    ]
    for slot, quote in enumerate(quotes):
        effects.append(f"\tset_variable = {{ global.cwic_stock_quote^{slot} = {quote} }}")
        effects.append(f"\tset_variable = {{ global.cwic_stock_prior_close^{slot} = {quote} }}")
    effects.append("\tfor_loop_effect = { end = cwic_stock_lots^num value = cwic_fx_s "
                   "set_variable = { cwic_stock_lots^cwic_fx_s = 0 } set_variable = { cwic_stock_cost^cwic_fx_s = 0 } }")
    for slot, lots in LEGACY_LOTS.items():
        effects.append(f"\tset_variable = {{ cwic_stock_lots^{slot} = {lots} }}")
    effects.extend([
        "\tset_variable = { cwic_stock_cost_total = 0 }",
        *("\t" + line for line in year_loops(MIGRATION_DAY, MIGRATION_DAY)),
        *("\t" + line for line in state_log("migrated")),
    ])
    for slot in LEGACY_LOTS:
        effects.append(f"\tset_variable = {{ global.cwic_fx_v1 = cwic_stock_cost^{slot} }}")
        effects.append(f'\tlog = "CWIC_FX;migrated_cost;{slot};[?global.cwic_fx_v1|5]"')
    effects.extend([
        "\tset_variable = { global.cwic_fx_v1 = cwic_stock_cost_total }",
        '\tlog = "CWIC_FX;migrated_cost_total;[?global.cwic_fx_v1|5];[?global.cwic_stock_engine|0]"',
        *("\t" + line for line in year_loops(MIGRATION_DAY + timedelta(days=1), MIGRATION_END)),
        '\tlog = "CWIC_FX;end;B"',
        "",
        "\t# C. Every market day of the campaign's span, fixed seeds.",
        '\tlog = "CWIC_FX;begin;C"',
        "\tcwic_fx_reset = yes",
        f"\tset_variable = {{ global.cwic_stock_fixed_seed = {RUN_SEED} }}",
        "\tset_variable = { global.cwic_fx_switches = 1 }",
        *("\t" + line for line in year_loops(RUN_START, RUN_END)),
        "\tset_variable = { global.cwic_fx_switches = 0 }",
        '\tlog = "CWIC_FX;end;C"',
        "",
        "\t# D. A market that opens on 1 January 1980.",
        '\tlog = "CWIC_FX;begin;D"',
        "\tcwic_fx_reset = yes",
        f"\tset_variable = {{ global.cwic_stock_fixed_seed = {LATE_SEED} }}",
        *("\t" + line for line in year_loops(LATE_START, LATE_START)),
        *("\t" + line for line in state_log("opened")),
        *("\t" + line for line in year_loops(LATE_START + timedelta(days=1), LATE_END)),
        '\tlog = "CWIC_FX;end;D"',
        "",
        *("\t" + line for line in part_e(market)),
        '\tlog = "CWIC_FX;complete"',
        "}",
        "",
        "# No asset quoted, nobody holding anything, no week under way.",
        "cwic_fx_reset = {",
        "\tfor_loop_effect = {",
        "\t\tend = global.cwic_stock_quote^num",
        "\t\tvalue = cwic_fx_s",
    ])
    for cell in ("quote", "prior_close", "open_quote", "target_close", "lots_out",
                 "was_default", "was_capitulated", "was_world_war"):
        effects.append(f"\t\tset_variable = {{ global.cwic_stock_{cell}^cwic_fx_s = 0 }}")
    effects.extend([
        "\t}",
        "\tclr_global_flag = cwic_stock_week_active",
        "}",
        "",
        "# One day of the stepped calendar: day cwic_fx_d of the year that starts on game day cwic_fx_first.",
        "cwic_fx_step_day = {",
        "\tset_variable = { global.cwic_stock_day = { value = cwic_fx_first add = cwic_fx_d } }",
        "\tif = {",
        "\t\tlimit = { check_variable = { cwic_fx_leap = 1 } check_variable = { cwic_fx_d > 58 } }",
        "\t\tadd_to_variable = { global.cwic_stock_day = 1 }",
        "\t}",
        "\tset_variable = { global.cwic_stock_weekday = { value = global.cwic_stock_day mod = 7 } }",
        "\tif = {",
        "\t\tlimit = { check_variable = { global.cwic_fx_switches = 1 } }",
    ])
    for day, script, _ in SWITCHES:
        effects.append(f"\t\tif = {{ limit = {{ check_variable = {{ global.cwic_stock_day = {game_day(day)} }} }} {script} }}")
    effects.extend([
        "\t}",
        "\tcwic_stock_run_day = yes",
        "}",
        "",
        "# The books of an AI government after its turn, slot by slot. global.cwic_fx_call tells the turns apart.",
        "cwic_fx_log_ai = {",
        "\tfor_loop_effect = {",
        "\t\tend = cwic_stock_lots^num",
        "\t\tvalue = cwic_fx_s",
        "\t\tset_variable = { global.cwic_fx_v0 = cwic_fx_s }",
        "\t\tset_variable = { global.cwic_fx_v1 = cwic_stock_order_result^cwic_fx_s }",
        "\t\tset_variable = { global.cwic_fx_v2 = cwic_stock_lots^cwic_fx_s }",
        "\t\tset_variable = { global.cwic_fx_v3 = cwic_stock_order_fee^cwic_fx_s }",
        "\t\tset_variable = { global.cwic_fx_v4 = cwic_stock_cost^cwic_fx_s }",
        "\t\tset_variable = { global.cwic_fx_v5 = global.cwic_stock_lots_out^cwic_fx_s }",
        '\t\tlog = "CWIC_FX;ai_slot;[?global.cwic_fx_call|0];[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|0];'
        '[?global.cwic_fx_v2|0];[?global.cwic_fx_v3|3];[?global.cwic_fx_v4|5];[?global.cwic_fx_v5|0]"',
        "\t}",
        "\tset_variable = { global.cwic_fx_v1 = cwic_stock_cost_total }",
        "\tset_variable = { global.cwic_fx_v2 = cwic_stock_fees_paid }",
        "\tset_variable = { global.cwic_fx_v3 = cwic_stock_carry }",
        "\tset_variable = { global.cwic_fx_v4 = currentMoney }",
        '\tlog = "CWIC_FX;ai_books;[?global.cwic_fx_call|0];[?global.cwic_fx_v1|5];[?global.cwic_fx_v2|5];'
        '[?global.cwic_fx_v3|5];[?global.cwic_fx_v4|5]"',
        "}",
        "",
        "# The receipt of the last order for cwic_stock_asset, and the books after it.",
        "cwic_fx_log_order = {",
        "\tset_variable = { global.cwic_fx_v0 = cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v1 = cwic_stock_order_result^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v2 = cwic_stock_order_lots^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v3 = cwic_stock_order_amount^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v4 = cwic_stock_order_fee^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v5 = cwic_stock_lots^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v6 = cwic_stock_cost^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v7 = cwic_stock_cost_total }",
        "\tset_variable = { global.cwic_fx_v8 = cwic_stock_carry }",
        "\tset_variable = { global.cwic_fx_v9 = currentMoney }",
        "\tset_variable = { global.cwic_fx_v10 = cwic_stock_realised }",
        "\tset_variable = { global.cwic_fx_v11 = cwic_stock_fees_paid }",
        "\tset_variable = { global.cwic_fx_v12 = global.cwic_stock_lots_out^cwic_stock_asset }",
        '\tlog = "CWIC_FX;order;[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|0];[?global.cwic_fx_v2|0];[?global.cwic_fx_v3|3];'
        "[?global.cwic_fx_v4|3];[?global.cwic_fx_v5|0];[?global.cwic_fx_v6|5];[?global.cwic_fx_v7|5];[?global.cwic_fx_v8|5];"
        '[?global.cwic_fx_v9|5];[?global.cwic_fx_v10|5];[?global.cwic_fx_v11|5];[?global.cwic_fx_v12|0]"',
        "}",
        "",
    ])
    actions = "\n".join([
        "# Generated by _tools/stock_market/fixture.py. A test fixture: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {PLAYER}",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_fx_done }",
        "\t\t\t\t\thas_global_flag = cwic_stock_ready",
        "\t\t\t\t\tcheck_variable = { grossdomesticproduct > 0 }",
        "\t\t\t\t\tcheck_variable = { global.cwic_stock_quote^0 > 0 }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_fx_done",
        "\t\t\t\tcwic_fx_run = yes",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    descriptor = 'name="CWIC Stock Market Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'
    return {
        "descriptor.mod": descriptor,
        "common/scripted_effects/zz_cwic_stock_fixture_effects.txt": "\n".join(effects),
        "common/on_actions/zz_cwic_stock_fixture_on_actions.txt": actions,
    }


# --- Reading the log ---------------------------------------------------------------

def read_log(path):
    """The fixture's lines, split by part."""
    parts = {"": []}
    current = ""
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"(CWIC_(?:FX|MKT|MKT_SEED|MKT_MIGRATED);.*)$", line)
        if not match:
            continue
        fields = match[1].strip().split(";")
        if fields[:2] == ["CWIC_FX", "begin"]:
            current = fields[2]
            parts[current] = []
        elif fields[:2] == ["CWIC_FX", "end"]:
            current = ""
        else:
            parts[current].append(fields)
    return parts


def counts(fields):
    return [fp.raw(text) for text in fields]


class Report:
    def __init__(self):
        self.rows = []

    def add(self, name, passed, detail=""):
        self.rows.append((name, bool(passed), detail))

    def show(self):
        for name, passed, detail in self.rows:
            print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
        failed = sum(not passed for _, passed, _ in self.rows)
        print(f"{len(self.rows) - failed} of {len(self.rows)} checks passed.")
        return failed == 0


def compare_weeks(logged, records, name, report):
    expected = [er.log_line(record).split(";") for record in records]
    got = [fields for fields in logged if fields[0] == "CWIC_MKT"]
    wrong = [(a, b) for a, b in zip(got, expected) if counts(a[1:]) != counts(b[1:])]
    detail = f"{len(got)} weekly lines against {len(expected)}"
    if wrong:
        detail += f"; first difference: game {';'.join(wrong[0][0])} reference {';'.join(wrong[0][1])}"
    report.add(name, got and len(got) == len(expected) and not wrong, detail)
    return got


def check_orders(market, lines, report):
    names = slot_names(market)
    economy = next(fields for fields in lines if fields[1] == "economy")
    day, gdp, debt = int(economy[2]), fp.raw(economy[3]), fp.raw(economy[4])
    limit = fp.multiply(gdp, er.gdp_limit_factor(market)) if gdp > 0 else None
    book = er.Portfolio(fp.raw(START_CASH), len(names))
    prices, lots_out, results = {}, [0] * len(names), {}
    received = [fields for fields in lines if fields[1] == "order"]
    queued = [fields for fields in lines if fields[1] == "queued"]
    in_default, wrong, position = False, [], 0

    def trade(label, slot, lots, price):
        nonlocal position
        rate = er.fee_rate(market, names[slot], day)
        code, fill = book.order(slot, lots, price, rate, limit, er.float_lots(market, names[slot]),
                                lots_out[slot], True, in_default)
        if code == er.BOUGHT:
            lots_out[slot] += fill.lots
        elif code == er.SOLD:
            lots_out[slot] += fill.lots
        amount = fill.shortfall if code == er.NO_CASH else price
        fee = fill.fee if code in (er.BOUGHT, er.SOLD) else 0
        expected = [slot * ONE, code * ONE, min(abs(lots), er.LARGEST_ORDER) * ONE, amount, fee, book.lots[slot] * ONE,
                    book.cost[slot], book.cost_total, book.carry, book.cash, book.realised, book.fees, lots_out[slot] * ONE]
        results[label] = code
        if position >= len(received) or counts(received[position][2:]) != expected:
            got = ";".join(received[position][2:]) if position < len(received) else "nothing"
            wrong.append(f"{label}: game {got} reference {';'.join(fp.show(value, 5) for value in expected)}")
        position += 1

    for step in ORDERS:
        kind = step[0]
        if kind == "price":
            prices[step[1]] = fp.raw(step[2])
        elif kind == "order":
            trade(step[1], step[2], step[3], prices.get(step[2], 0))
        elif kind == "queue":
            prices[step[2]] = fp.raw(step[4])
            trade(step[1], step[2], step[3], prices[step[2]])
        elif kind == "loop":
            for index in range(step[1]):
                trade(f"round trip {index} buy", 0, 1, loop_price(index, step[2], step[3]))
                trade(f"round trip {index} sell", 0, -1, loop_price(index, step[2], step[3], step[4]))
            prices[0] = loop_price(step[1] - 1, step[2], step[3], step[4])
        elif kind == "default":
            in_default = step[1]
        elif kind == "lots_out":
            lots_out[step[1]] = er.float_lots(market, names[step[1]]) if step[2] == "float" else step[2]
        elif kind == "cost_total":
            change = fp.raw(OVER_ANY_CAP)
            book.cost_total = fp.add(book.cost_total, change if step[1] == "add" else -change)
        elif kind == "cash":
            book.cash = fp.raw(step[1])

    report.add("orders: every receipt and the books after it equal the reference", not wrong and position == len(received),
               f"{len(received)} orders" + (f"; {wrong[0]}" if wrong else ""))
    report.add("multi-lot buy, sell and weekend queue",
               results.get("buy5") == er.BOUGHT and results.get("sell2") == er.SOLD and results.get("buy25") == er.BOUGHT
               and results.get("weekend_buy3") == er.BOUGHT and queued and queued[0][2:] == ["3", "0", "1"],
               "queued line " + (";".join(queued[0][2:]) if queued else "missing"))
    report.add("exact cash over 100 orders", not wrong and sum(1 for label in results if label.startswith("round trip")) == 100)
    no_loan = next((fields for fields in lines if fields[1] == "no_loan"), None)
    report.add("no automatic loan",
               results.get("buy_without_cash") == er.NO_CASH and results.get("buy_with_no_cash") == er.NO_CASH
               and no_loan is not None and fp.raw(no_loan[2]) == debt and no_loan[3] == economy[5],
               f"debt {economy[4]} in {economy[5]} loans before, "
               + (f"{no_loan[2]} in {no_loan[3]} after" if no_loan else "no line after"))
    fees = [fields for fields in lines if fields[1] == "fee"]
    fee_ok = len(fees) == len(FEE_PROBES) and all(
        fp.raw(fields[4]) == er.fee_rate(market, names[slot], game_day(iso_date(day)))
        for fields, (slot, day) in zip(fees, FEE_PROBES))
    report.add("commission charged, at the venue's rate for the date", fee_ok and book.fees > 0 and not wrong,
               ", ".join(f"{fields[2]}@{fields[3]}={fields[4]}" for fields in fees))
    report.add("both caps refuse a purchase and never a sale",
               results.get("buy_over_asset_cap") == er.OVER_ASSET_CAP and results.get("buy_over_gdp_cap") == er.OVER_GDP_CAP
               and results.get("sell_over_gdp_cap") == er.SOLD and results.get("buy_huge") in (er.OVER_GDP_CAP, er.OVER_ASSET_CAP)
               and results.get("sell_in_default") == er.SOLD and results.get("buy_in_default") == er.IN_DEFAULT,
               f"GDP {economy[3]} billion")


def state_fields(asset, lots_out):
    return [asset.slot * ONE, asset.quote, asset.level, asset.transient, asset.persistent, asset.deviation,
            asset.rng_a, asset.rng_b, asset.rng_d, lots_out * ONE, asset.open_quote, asset.target_close, asset.prior_close]


def check_migration(market, lines, report):
    engine = er.Engine(market, fixed_seed=MIGRATION_SEED)
    engine.day, engine.weekday = game_day(MIGRATION_DAY), MIGRATION_DAY.weekday()
    engine.week = week_of(MIGRATION_DAY)
    quotes = legacy_quotes(market)
    for asset in engine.assets:
        asset.prior_close = quotes[asset.slot] * ONE
        engine.migrate(asset, quotes[asset.slot] * ONE)
    states = [fields for fields in lines if fields[1] == "migrated"]
    expected = [state_fields(asset, LEGACY_LOTS.get(asset.slot, 0)) for asset in engine.assets]
    wrong = [(got, want) for got, want in zip(states, expected) if counts(got[2:]) != want]
    costs = {int(fields[2]): fp.raw(fields[3]) for fields in lines if fields[1] == "migrated_cost"}
    total = next((fields for fields in lines if fields[1] == "migrated_cost_total"), ["", "", "-1", "0"])
    cost_ok = (costs == {slot: lots * quotes[slot] * ONE for slot, lots in LEGACY_LOTS.items()}
               and fp.raw(total[2]) == sum(costs.values()) and total[3] == "2")
    detail = f"{len(states)} assets"
    if wrong:
        detail += "; game " + ";".join(wrong[0][0][2:]) + " reference " + ";".join(fp.show(v, 5) for v in wrong[0][1])
    report.add("old-save migration: state, seeds, holdings at cost", len(states) == len(expected) and not wrong and cost_ok, detail)
    engine.run(MIGRATION_DAY, MIGRATION_END)
    weeks = compare_weeks(lines, engine.records, "old-save migration: the following weeks", report)
    if weeks:
        first, last = fp.raw(weeks[0][7]), fp.raw(weeks[-len(engine.assets)][7])
        report.add("old-save migration: the gap to the record fades", abs(last) < abs(first),
                   f"passing factor of slot 0 from {weeks[0][7]} to {weeks[-len(engine.assets)][7]}")


def check_run(market, lines, report):
    names = slot_names(market)
    engine = er.Engine(market, fixed_seed=RUN_SEED)
    for day, _, action in SWITCHES:
        if action and action[0] in ("shock", "shocks"):
            pairs = [action[1:]] if action[0] == "shock" else action[1]
            for host, name in pairs:
                for slot in ([None] if host is None else host_slots(market, host)):
                    engine.shocks.setdefault((week_of(day), slot), []).append(name)
    switches = {day: action for day, _, action in SWITCHES if action and action[0] == "wiggle"}
    for day in er.game_days(RUN_START, RUN_END):
        if day in switches:
            engine.wiggle = switches[day][1]
        engine.run_day(day)
    weeks = compare_weeks(lines, engine.records, "1949 to 1991: every weekly close equals the reference", report)
    seeds = [fields for fields in lines if fields[0] == "CWIC_MKT_SEED"]
    report.add("1949 to 1991: seeds as asked", len(seeds) == len(names) and all(
        counts(fields[3:]) == list(er.fixed_seeds(RUN_SEED, int(fields[2]))) for fields in seeds), f"{len(seeds)} seed lines")
    by_year = {}
    for record in engine.records:
        year = (date(1, 1, 1) + timedelta(days=record.day)).year
        by_year[year] = (by_year.get(year, 0) + record.close) % 1000000007
    got_year = {}
    for fields in weeks:
        year = (date(1, 1, 1) + timedelta(days=int(fields[2]))).year
        got_year[year] = (got_year.get(year, 0) + fp.raw(fields[4])) % 1000000007
    report.add("1949 to 1991: yearly checksums", got_year == by_year, f"{len(by_year)} years")
    for leap_day in (date(1952, 2, 29), date(1980, 2, 29)):
        week = week_of(leap_day)
        thursday = game_day(leap_day - timedelta(days=1))
        rows = [fields for fields in weeks if int(fields[1]) == week]
        expected = {record.slot: record for record in engine.records if record.week == week}
        report.add(f"the week of {leap_day}: dated Thursday and closed at its target",
                   len(rows) == len(names) and all(int(fields[2]) == thursday and fp.raw(fields[4]) == expected[int(fields[3])].close
                                                   for fields in rows), f"{len(rows)} lines, day {thursday}")
    anchors = {asset.slot: set(asset.path.anchors) for asset in engine.assets}
    off = [fields for fields in weeks if int(fields[1]) in anchors[int(fields[3])] and fp.raw(fields[6]) != 0]
    report.add("no deviation in any sourced week", weeks and not off, f"{len(off)} sourced weeks with a deviation")
    quiet = [fields for fields in weeks if week_of(date(1985, 1, 7)) <= int(fields[1]) < week_of(date(1986, 1, 6))]
    report.add("record-only prices: no deviation while the switch is on",
               quiet and all(fp.raw(fields[6]) == 0 for fields in quiet), f"{len(quiet)} lines in 1985")
    war = week_of(date(1962, 10, 22))
    before = {int(fields[3]): fp.raw(fields[8]) for fields in weeks if int(fields[1]) == war - 1}
    struck = [fields for fields in weeks if int(fields[1]) == war]
    after = [fields for fields in weeks if int(fields[1]) == war + 1]
    share = fp.raw(str(market.catalog["engine"]["shocks"]["world_war"]["persistent"]))
    report.add("world war strikes every asset, once",
               len(struck) == len(names)
               and all(fp.raw(fields[8]) == fp.multiply(before[int(fields[3])], share) for fields in struck)
               and [fields[8] for fields in after] == [fields[8] for fields in struck],
               "lasting factors " + ",".join(fields[8] for fields in struck))
    default = week_of(date(1955, 3, 7))
    tokyo = [fields for fields in weeks if int(fields[1]) == default and int(fields[3]) in host_slots(market, "JAP")]
    others = [fields for fields in weeks if int(fields[1]) == default and int(fields[3]) not in host_slots(market, "JAP")]
    cut = fp.raw(str(market.catalog["engine"]["shocks"]["default"]["persistent"]))
    report.add("a default strikes the host's exchange only",
               tokyo and all(fp.raw(fields[8]) == cut for fields in tokyo) and all(fp.raw(fields[8]) == ONE for fields in others),
               "lasting factors " + ",".join(fields[8] for fields in tokyo + others))


def check_late_start(market, lines, report):
    engine = er.Engine(market, fixed_seed=LATE_SEED)
    engine.run_day(LATE_START)
    states = [fields for fields in lines if fields[1] == "opened"]
    expected = [state_fields(asset, 0) for asset in engine.assets]
    wrong = [(got, want) for got, want in zip(states, expected) if counts(got[2:]) != want]
    week = week_of(LATE_START) - 1
    at_history = all(fp.raw(fields[14]) == er.round_price(market.path(key).level(week))
                     for fields, key in zip(states, slot_names(market)))
    detail = ", ".join(f"{fields[2]}:{fields[14]}" for fields in states)
    if wrong:
        detail = "game " + ";".join(wrong[0][0][2:]) + " reference " + ";".join(fp.show(v, 5) for v in wrong[0][1])
    report.add("a 1980 start opens at the historical levels", len(states) == len(expected) and not wrong and at_history, detail)
    engine.run(LATE_START + timedelta(days=1), LATE_END)
    compare_weeks(lines, engine.records, "a 1980 start: its first week", report)


def check_ai(market, lines, report):
    names = slot_names(market)
    country = next((fields for fields in lines if fields[1] == "ai_country"), None)
    slots = {call: [fields for fields in lines if fields[1] == "ai_slot" and fields[2] == call] for call in ("1", "2")}
    books = {fields[2]: fields for fields in lines if fields[1] == "ai_books"}
    if country is None or len(slots["1"]) != len(names) or len(slots["2"]) != len(names) or len(books) != 2:
        report.add("AI trading: both turns are in the log", False,
                   f"{len(slots['1'])} and {len(slots['2'])} slot lines, {len(books)} book lines")
        return
    capped = {slot for slot, key in enumerate(names) if er.float_lots(market, key) is not None}
    tried = [fields for fields in slots["1"] if fields[4] != "0"]
    held = [fields for fields in slots["1"] if fields[5] != "0"]
    cash = fp.raw(START_CASH)
    report.add("AI trading: refused when the asset's cap is full",
               len(tried) == 1 and int(tried[0][3]) in capped and int(tried[0][4]) == er.OVER_ASSET_CAP and not held
               and counts(books["1"][3:]) == [0, 0, 0, cash],
               f"{AI_TRADER}, id {country[3]}: " + (f"slot {tried[0][3]} result {tried[0][4]}" if tried else "no order")
               + f", {len(held)} positions")
    bought = [fields for fields in slots["2"] if fields[5] != "0"]
    if len(bought) != 1:
        report.add("AI trading: one lot bought, commission paid", False, f"{len(bought)} positions")
        return
    slot = int(bought[0][3])
    gdp = fp.raw(country[4])
    limit = fp.multiply(gdp, er.gdp_limit_factor(market)) if gdp > 0 else None
    book = er.Portfolio(cash, len(names))
    rate = er.fee_rate(market, names[slot], game_day(RUN_START))
    code, fill = book.order(slot, 1, fp.raw(AI_QUOTES[slot]), rate, limit, er.float_lots(market, names[slot]), 0)
    expected_slot = [slot * ONE, code * ONE, ONE, fill.fee if fill else 0, book.cost[slot], ONE]
    expected_books = [book.cost_total, book.fees, book.carry, book.cash]
    report.add("AI trading: one lot bought, commission paid",
               code == er.BOUGHT and book.fees > 0 and counts(bought[0][3:]) == expected_slot
               and counts(books["2"][3:]) == expected_books,
               f"slot {slot} at {AI_QUOTES[slot]}: game cost {bought[0][7]}, fee {bought[0][6]}; "
               f"reference cost {fp.show(book.cost[slot], 5)}, fee {fp.show(book.fees, 3)}")


def render_preview(weeks):
    orders = []
    for slot, lots in PREVIEW_ORDERS:
        orders.extend([
            f"\t\t\t\t\tset_temp_variable = {{ cwic_stock_asset = {slot} }}",
            f"\t\t\t\t\tset_temp_variable = {{ cwic_stock_order = {lots} }}",
            "\t\t\t\t\tcwic_stock_submit_order = yes",
        ])
    actions = "\n".join([
        "# Generated by _tools/stock_market/fixture.py. For a screenshot: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {PLAYER}",
        "\t\t\t\t\thas_global_flag = cwic_stock_ready",
        "\t\t\t\t\tcheck_variable = { grossdomesticproduct > 0 }",
        "\t\t\t\t\tcheck_variable = { global.cwic_stock_quote^0 > 0 }",
        "\t\t\t\t\tcheck_variable = { global.cwic_stock_weekday < 5 }",
        "\t\t\t\t}",
        "\t\t\t\tif = {",
        "\t\t\t\t\tlimit = { NOT = { has_global_flag = cwic_fx_preview_bought } }",
        "\t\t\t\t\tset_global_flag = cwic_fx_preview_bought",
        f"\t\t\t\t\tset_variable = {{ global.cwic_fx_preview_day = {{ value = global.cwic_stock_day add = {7 * weeks} }} }}",
        *orders,
        '\t\t\t\t\tlog = "CWIC_FX;preview_bought"',
        "\t\t\t\t}",
        "\t\t\t\telse_if = {",
        "\t\t\t\t\tlimit = {",
        "\t\t\t\t\t\tNOT = { has_global_flag = cwic_fx_preview_open }",
        "\t\t\t\t\t\tcheck_variable = { global.cwic_stock_day > global.cwic_fx_preview_day }",
        "\t\t\t\t\t}",
        "\t\t\t\t\tset_global_flag = cwic_fx_preview_open",
        "\t\t\t\t\tcountry_event = { id = cwic_stock_market_debug.1 }",
        '\t\t\t\t\tlog = "CWIC_FX;preview_open"',
        "\t\t\t\t}",
        "\t\t\t}",
        "\t\t\t# Once a day, the first country to find the open tab's snapshot on today's market day says so.",
        "\t\t\t# The hour in the log stamp shows how late in the day the tab caught up.",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        "\t\t\t\t\thas_global_flag = cwic_fx_preview_open",
        "\t\t\t\t\tNOT = { check_variable = { global.cwic_fx_fresh_day = global.cwic_stock_day } }",
        f"\t\t\t\t\t{PLAYER} = {{",
        "\t\t\t\t\t\tcheck_variable = { cwic_markets_week = global.cwic_stock_week }",
        "\t\t\t\t\t\tcheck_variable = { cwic_markets_weekday = global.cwic_stock_weekday }",
        "\t\t\t\t\t}",
        "\t\t\t\t}",
        "\t\t\t\tset_variable = { global.cwic_fx_fresh_day = global.cwic_stock_day }",
        "\t\t\t\tadd_to_variable = { global.cwic_fx_fresh_count = 1 }",
        '\t\t\t\tlog = "CWIC_FX;tab_fresh;[?global.cwic_stock_day|0];[?global.cwic_fx_fresh_count|0]"',
        "\t\t\t\tif = {",
        f"\t\t\t\t\tlimit = {{ check_variable = {{ global.cwic_fx_fresh_count = {PREVIEW_FRESH_DAYS} }} }}",
        '\t\t\t\t\tlog = "CWIC_FX;tab_fresh_done"',
        "\t\t\t\t}",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    descriptor = 'name="CWIC Stock Market Preview"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'
    return {"descriptor.mod": descriptor, "common/on_actions/zz_cwic_stock_preview_on_actions.txt": actions}


def check(path):
    market = MarketData()
    parts = read_log(path)
    report = Report()
    report.add("the fixture ran to its end", ["CWIC_FX", "complete"] in parts.get("", []))
    for name, function in (("A", check_orders), ("B", check_migration), ("C", check_run), ("D", check_late_start),
                           ("E", check_ai)):
        if name in parts:
            function(market, parts[name], report)
        else:
            report.add(f"part {name} is in the log", False)
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check", "preview"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    parser.add_argument("--weeks", type=int, default=26, help="preview: weeks of play before the tab opens")
    args = parser.parse_args()
    if args.action in ("write", "preview"):
        files = render(MarketData()) if args.action == "write" else render_preview(args.weeks)
        for name, text in files.items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text.encode("utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not check(args.path):
        sys.exit(1)


if __name__ == "__main__":
    main()
