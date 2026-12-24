"""An in-game test of the price engine and a state fund's dealing against the Python reference.

  py -3.9 _tools/stock_market/fixture.py write <folder>   writes a small test mod there
  py -3.9 _tools/stock_market/fixture.py check <game.log> compares what the game logged
  py -3.9 _tools/stock_market/fixture.py write-reload <folder>   writes the real-calendar test instead
  py -3.9 _tools/stock_market/fixture.py check-reload <game.log> checks its post-load log

Load the test mod after Cold War Iron Curtain and start a 1949 game as the United
States. On the first day with an economy the fixture, in one go:
  A. places a fixed list of a fund's orders at fixed prices (commission, caps, the fund's own cash);
  B. turns the market into a first-engine campaign and migrates it;
  C. steps the market through every day from 23 May 1949 to the end of 1991 with fixed seeds,
     with a default, a world war and a spell of record-only prices on the way (company shares
     included: one quoted from the start, one whose listing opens in 1956);
  D. opens a market on 1 January 1980;
  F. opens the screen and goes through its views;
  G. pays out the shares, options and queued orders of a fourth-engine campaign, once;
  H. tests paging in all three screen styles;
  I. calls the content API for reads, history, a fund's holdings and weekly shocks,
  J. compares economic events, closures and capital controls,
  K. tests both IPO bookmarks and two sales of one issue,
  L. holds lots of two shares into the end of their listings.
With the market or economy disabled, use check-disabled instead to verify the refusal paths.
The game logs each result; `check` replays the same steps in engine_reference.py and
compares every number. The run changes the campaign beyond use: throw it away.

"""

import argparse
import calendar
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import engine_reference as er
import fixedpoint as fp
import fixture_content
import fixture_endings
import fixture_ipo
import fixture_links
from history_path import game_day, week_of
from issuers import record_slots
from market_data import MarketData, iso_date

ONE = fp.SCALE
PLAYER = "USA"
START_CASH = "50000"  # the fund's, in thousandths of a treasury unit
TREASURY = "50"
RUN_START, RUN_END = date(1949, 5, 23), date(1991, 12, 31)
RUN_SEED, MIGRATION_SEED, LATE_SEED = 12345, 777, 4242
MIGRATION_DAY, MIGRATION_END = date(1960, 1, 2), date(1960, 3, 5)  # a Saturday, then nine weeks
LATE_START, LATE_END = date(1980, 1, 1), date(1980, 1, 5)
OLD_SLOTS = 9  # Part B and the state samples keep to the slots of the first campaigns, 0 to 8.
LEGACY_LOTS = {0: 42, 2: 11, 6: 3}
OVER_ANY_CAP = "90000000"  # thousandths of a treasury unit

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
    ("price", 3, "101.56"), ("order", "buy3", 3, 3),
    ("loop", 50, "97.531", "0.917", "0.333"),
    ("order", "sell_rest_nyse", 0, -3),
    ("default", True), ("order", "buy_in_default", 0, 1), ("order", "sell_in_default", 2, -1), ("default", False),
    ("lots_out", 0, "float"), ("order", "buy_over_asset_cap", 0, 1), ("lots_out", 0, 0),
    ("cost_total", "add"), ("order", "buy_over_gdp_cap", 5, 1), ("order", "sell_over_gdp_cap", 2, -4),
    ("cost_total", "subtract"),
    ("order", "buy_huge", 5, 1001),
    ("cash", "5"), ("order", "buy_without_cash", 5, 1),
    ("cash", "0"), ("order", "buy_with_no_cash", 5, 1),
    ("cash", START_CASH),
]
FEE_PROBES = [(0, "1949-05-23"), (0, "1975-04-30"), (0, "1975-05-01"), (3, "1947-07-31"), (3, "1949-05-23"),
              (3, "1963-08-01"), (3, "1974-04-30"), (3, "1974-05-01"), (3, "1984-03-12"), (3, "1986-10-27"),
              (1, "1980-01-01"), (6, "1991-12-31")]


def slot_names(market):
    """{slot: key} of every security with a record, in slot order. The issuers' slots lie between them."""
    return dict(sorted((definition["slot"], key) for key, definition in market.assets.items()))


def host_slots(market, host):
    result = []
    for slot, key in slot_names(market).items():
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
    for slot, key in list(slot_names(market).items())[:OLD_SLOTS]:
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
        "set_variable = { global.cwic_stock_k = 20 }",
        f"set_variable = {{ currentMoney = {TREASURY} }}",
        f"set_variable = {{ cwic_st_fund_cash = {START_CASH} }}",
        *(f"set_variable = {{ {name} = 0 }}" for name in ("cwic_stock_cost_total", "cwic_stock_realised", "cwic_stock_fees_paid")),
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
        elif kind == "loop":
            _, count, start, pace, extra = step
            lines.extend([
                "# Fifty round trips at changing prices: cash and cost must stay exact.",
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
            lines.append(f"set_variable = {{ cwic_st_fund_cash = {step[1]} }}")
    lines.extend([
        "set_variable = { global.cwic_fx_v1 = currentDebt }",
        "set_variable = { global.cwic_fx_v2 = debtTotalsArray^num }",
        "set_variable = { global.cwic_fx_v3 = currentMoney }",
        'log = "CWIC_FX;no_loan;[?global.cwic_fx_v1|5];[?global.cwic_fx_v2|0];[?global.cwic_fx_v3|5]"',
    ])
    for slot, day in FEE_PROBES:
        lines.extend([
            f"set_temp_variable = {{ cwic_stock_asset = {slot} }}",
            "set_temp_variable = { cwic_stock_order = 1 }",
            "set_variable = { global.cwic_fx_day = global.cwic_stock_day }",
            f"set_variable = {{ global.cwic_stock_day = {game_day(iso_date(day))} }}",
            "cwic_stock_read_fee = yes",
            "set_variable = { global.cwic_stock_day = global.cwic_fx_day }",
            "set_variable = { global.cwic_fx_v1 = cwic_stock_fee_rate }",
            f'log = "CWIC_FX;fee;{slot};{day};[?global.cwic_fx_v1|5]"',
        ])
    lines.append('log = "CWIC_FX;end;A"')
    return lines


VIEW_CLICKS = ("state", "portfolio", "history", "venture", "trading", "back")


def view_cases():
    return ['log = "CWIC_FX;begin;F"', "set_global_flag = cwic_stock_log_clicks", "cwic_stock_open_screen = yes",
            *(f"cwic_stock_click_{name} = yes" for name in VIEW_CLICKS),
            "clr_global_flag = cwic_stock_log_clicks", 'log = "CWIC_FX;end;F"']


# Part H: the asset list's own arrows. (step, rows moved in pages or rows); every slot is quoted first, then the
# look gadget goes round: Workbench 1.x (six rows), the last slot is delisted so the window closes up,
# Workbench 2.x (six rows), and the classic page returns. A move of "page" or "-page" is one page of the page size in force.
PAGE_CLICKS = [("rows_up", -1), ("rows_down", 1), ("rows_page_down", "page"), ("rows_down", 1),
               ("mf", 0), ("rows_page_up", "-page"), ("rows_page_down", "page"), ("rows_up", -1),
               ("wb1", 0), ("rows_page_up", "-page"), ("rows_down", 1), ("rows_down", 1),
               ("delist", 0), ("wb2", 0), ("rows_page_down", "page"), ("rows_up", -1),
               ("classic", 0), ("rows_page_down", "page"), ("rows_up", -1)]
PAGE_ROWS = {"classic": 5, "mf": 18, "wb1": 6, "wb2": 6}      # one press of the look gadget reaches the next


def page_log(rows):
    cells = ";".join(f"[?cwic_stock_screen_rows^{i}|0]" for i in range(rows))
    return (f'log = "CWIC_FX;rows;[?global.cwic_stock_listed_slots^num|0];[?cwic_stock_screen_top|0];'
            f'[?cwic_stock_screen_rows_below|0];[?cwic_stock_screen_rows^num|0];[?cwic_stock_screen_page|0];{cells}"')


def page_cases():
    page = PAGE_ROWS["classic"]
    lines = ['log = "CWIC_FX;begin;H"',
             "clr_country_flag = cwic_stock_ui_force_wb1", "clr_country_flag = cwic_stock_ui_force_wb2",
             "clr_country_flag = cwic_stock_ui_force_mf", "clr_country_flag = cwic_stock_screen_venture", "set_country_flag = cwic_stock_ui_force_classic",
             "for_loop_effect = {", "	end = global.cwic_stock_quote^num", "	value = cwic_fx_s",
             "	set_variable = { global.cwic_stock_quote^cwic_fx_s = 100 }", "}",
             "cwic_stock_open_screen = yes", page_log(page)]
    for step, _ in PAGE_CLICKS:
        if step == "delist":
            lines += ["set_temp_variable = { cwic_fx_last = global.cwic_stock_quote^num }",
                      "subtract_from_temp_variable = { cwic_fx_last = 1 }",
                      "set_variable = { global.cwic_stock_quote^cwic_fx_last = 0 }",
                      "cwic_stock_list_tradable_slots = yes", "cwic_stock_screen_refresh = yes"]
        elif step in PAGE_ROWS:
            # The look gadget's effect itself changes the look and rebuilds the rows.
            lines.append("cwic_stock_click_toggle_ui = yes")
            page = PAGE_ROWS[step]
        else:
            lines.append(f"cwic_stock_click_{step} = yes")
        lines.append(page_log(page))
    return lines + ["clr_country_flag = cwic_stock_ui_force_classic", 'log = "CWIC_FX;end;H"']


def expected_pages(slots):
    """The window after opening and after each step: listed, top, below, rows, page size, then the rows."""
    def window(listed, top, page):
        top = max(0, min(top, len(listed) - page))
        rows = listed[top:top + page]
        return top, [len(listed), top, len(listed) - top - len(rows), len(rows), page] + rows + [0] * (page - len(rows))
    page = PAGE_ROWS["classic"]
    listed = sorted(range(slots), key=lambda slot: (slot not in record_slots(), slot))
    top, state = window(listed, 0, page)
    states = [state]
    for step, move in PAGE_CLICKS:
        if step == "delist":
            listed = [slot for slot in listed if slot != slots - 1]
        if step in PAGE_ROWS:
            page = PAGE_ROWS[step]
        move = {"page": page, "-page": -page}.get(move, move)
        top, state = window(listed, top + move, page)
        states.append(state)
    return states


def check_pages(market, lines, report):
    rows = [[int(cell) for cell in row[2:]] for row in lines if row[:2] == ["CWIC_FX", "rows"]]
    want = expected_pages(rows[0][0]) if rows else []
    report.add("asset list arrows: one row a click, a page on shift, clamped at both ends, on delisting and on "
               "each look's page size", bool(rows) and rows == want,
               f"game {rows}; reference {want}" if rows != want else f"{len(rows)} windows")


# Part G: the book of a fourth-engine campaign, paid out by the migration. Shares {slot: (lots, cost)}, options
# (slot, 1 call or -1 put, strike, contracts, cost) and the fraction it carried; a queued order is dropped.
CLOSE_DAY = date(1960, 1, 5)      # a Tuesday
CLOSE_QUOTES = {0: "104.373", 1: "88.001", 2: "51.249", 3: "97.77"}
CLOSE_LOTS = {0: (31, "640.5"), 1: (12, "250"), 2: (7, "66.123")}
CLOSE_OPTIONS = [(0, 1, "90.5", 2, "3.25"), (2, -1, "60", 3, "11.7"), (2, 1, "75", 1, "2.4"), (3, -1, "110.125", 5, "8")]
CLOSE_CARRY = "0.41237"


def close_log(label):
    names = ["currentMoney", "cwic_stock_closed_positions", "cwic_stock_closed_gain", "cwic_stock_closed_cash", "cwic_stock_cost_total",
             "cwic_opt_asset^num", "cwic_stock_pending^num", "global.cwic_stock_held^num", "global.cwic_stock_opt_ncdf^num",
             "global.cwic_stock_engine", *(f"cwic_stock_lots^{slot}" for slot in CLOSE_LOTS),
             *(f"global.cwic_stock_lots_out^{slot}" for slot in CLOSE_LOTS)]
    return [*(f"set_variable = {{ global.cwic_fx_c{i} = {name} }}" for i, name in enumerate(names)),
            f'log = "CWIC_FX;closed;{label};' + ";".join(f"[?global.cwic_fx_c{i}|5]" for i in range(len(names))) + '"']


def close_cases():
    lines = ['log = "CWIC_FX;begin;G"', "cwic_fx_reset = yes", "cwic_stock_init_portfolio = yes",
             f"set_variable = {{ global.cwic_stock_fixed_seed = {MIGRATION_SEED} }}",
             "for_loop_effect = { end = cwic_stock_lots^num value = cwic_fx_s set_variable = { cwic_stock_lots^cwic_fx_s = 0 } "
             "set_variable = { cwic_stock_cost^cwic_fx_s = 0 } }",
             f"set_variable = {{ currentMoney = {TREASURY} }}", f"set_variable = {{ cwic_stock_carry = {CLOSE_CARRY} }}",
             "set_country_flag = cwic_opt_has_positions", "set_country_flag = cwic_stock_pending_orders",
             "add_to_array = { cwic_stock_pending = 3 }", "add_to_array = { global.cwic_stock_held = 1 }",
             "add_to_array = { global.cwic_stock_opt_ncdf = 0.5 }", *year_loops(CLOSE_DAY, CLOSE_DAY)]
    lines += [f"set_variable = {{ global.cwic_stock_quote^{slot} = {quote} }}" for slot, quote in CLOSE_QUOTES.items()]
    for slot, (lots, cost) in CLOSE_LOTS.items():
        lines += [f"set_variable = {{ cwic_stock_lots^{slot} = {lots} }}", f"set_variable = {{ cwic_stock_cost^{slot} = {cost} }}",
                  f"set_variable = {{ global.cwic_stock_lots_out^{slot} = {lots + 4} }}"]
    for row in CLOSE_OPTIONS:
        lines += [f"add_to_array = {{ cwic_opt_{key} = {value} }}" for key, value in zip(("asset", "type", "strike", "contracts", "cost"), row)]
    return [*lines, "set_variable = { global.cwic_stock_engine = 4 }", "cwic_stock_prepare_day = yes", *close_log("once"),
            "cwic_stock_prepare_day = yes", *close_log("again"), 'log = "CWIC_FX;end;G"']


def state_log(tag):
    """Lines that log the engine state of every slot."""
    return [
        "for_loop_effect = {",
        f"\tend = {OLD_SLOTS}",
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
        (f'\tlog = "CWIC_FX;{tag};[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|3];[?global.cwic_fx_v2|5];[?global.cwic_fx_v3|5];'
        "[?global.cwic_fx_v4|5];[?global.cwic_fx_v5|5];[?global.cwic_fx_v6|0];[?global.cwic_fx_v7|0];[?global.cwic_fx_v8|0];"
        '[?global.cwic_fx_v9|0];[?global.cwic_fx_v10|3];[?global.cwic_fx_v11|3];[?global.cwic_fx_v12|3]"'),
        "}",
    ]


def day_index(day):
    """Zero-based index on the 365-day game calendar."""
    number = day.timetuple().tm_yday - 1
    return number - 1 if calendar.isleap(day.year) and number > 59 else number


def year_loops(start, end):
    """One loop per calendar year over the game's 365 days; the game has no 29 February."""
    lines = []
    for year in range(start.year, end.year + 1):
        first = max(start, date(year, 1, 1))
        last = min(end, date(year, 12, 31))
        lines.extend([
            f"set_temp_variable = {{ cwic_fx_first = {game_day(date(year, 1, 1))} }}",
            f"set_temp_variable = {{ cwic_fx_leap = {int(calendar.isleap(year))} }}",
            f"for_loop_effect = {{ start = {day_index(first)} end = {day_index(last) + 1} value = cwic_fx_d cwic_fx_step_day = yes }}",
        ])
    return lines


DESCRIPTOR = 'name="CWIC Stock Market Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'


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
        "\tset_variable = { cwic_stock_carry = 0 }",
        f"\tset_variable = {{ currentMoney = {TREASURY} }}",
        *("\t" + line for line in year_loops(MIGRATION_DAY, MIGRATION_DAY)),
        *("\t" + line for line in state_log("migrated")),
    ])
    for slot in LEGACY_LOTS:
        effects.append(f"\tset_variable = {{ global.cwic_fx_v1 = cwic_stock_cost^{slot} }}")
        effects.append(f'\tlog = "CWIC_FX;migrated_cost;{slot};[?global.cwic_fx_v1|5]"')
    effects.extend([
        "\tset_variable = { global.cwic_fx_v1 = cwic_stock_cost_total }",
        "\tset_variable = { global.cwic_fx_v2 = currentMoney }",
        '\tlog = "CWIC_FX;migrated_cost_total;[?global.cwic_fx_v1|5];[?global.cwic_stock_engine|0];[?global.cwic_fx_v2|5]"',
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
        *("\t" + line for line in view_cases()),
        *("\t" + line for line in close_cases()),
        *("\t" + line for line in page_cases()),
        *("\t" + line for line in fixture_content.cases(year_loops)),
        *("\t" + line for line in fixture_links.cases(year_loops, market)),
        *("\t" + line for line in fixture_ipo.cases()),
        *("\t" + line for line in fixture_endings.cases(year_loops)),
        '\tlog = "CWIC_FX;complete"',
        "}",
        "",
        "# No asset quoted, nobody holding anything, no week under way.",
        "cwic_fx_reset = {",
        # Historical price-path and migration replays keep their original universe.
        # Parts I and K explicitly rewind the IPO calendar after this reset.
        "\tclear_array = global.cwic_ipo_due",
        "\tclear_array = global.cwic_ipo_tape",
        "\tclear_array = global.cwic_stock_listed_slots",
        "\tclr_global_flag = cwic_ipo_calendar_ready",
        "\tset_variable = { global.cwic_ipo_cursor = global.cwic_ipo_date^num }",
        "\tfor_loop_effect = {",
        "\t\tend = global.cwic_stock_quote^num",
        "\t\tvalue = cwic_fx_s",
    ])
    for field in ("state", "day", "stamp", "week", "origin", "anchor", "signal"):
        effects.append(f"\t\tset_variable = {{ global.cwic_ipo_{field}^cwic_fx_s = 0 }}")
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
        "\tset_variable = { global.cwic_fx_v8 = cwic_stock_order_cash^cwic_stock_asset }",
        "\tset_variable = { global.cwic_fx_v9 = cwic_st_fund_cash }",
        "\tset_variable = { global.cwic_fx_v10 = cwic_stock_realised }",
        "\tset_variable = { global.cwic_fx_v11 = cwic_stock_fees_paid }",
        "\tset_variable = { global.cwic_fx_v12 = global.cwic_stock_lots_out^cwic_stock_asset }",
        ('\tlog = "CWIC_FX;order;[?global.cwic_fx_v0|0];[?global.cwic_fx_v1|0];[?global.cwic_fx_v2|0];[?global.cwic_fx_v3|3];'
        "[?global.cwic_fx_v4|3];[?global.cwic_fx_v5|0];[?global.cwic_fx_v6|5];[?global.cwic_fx_v7|5];[?global.cwic_fx_v8|5];"
        '[?global.cwic_fx_v9|5];[?global.cwic_fx_v10|5];[?global.cwic_fx_v11|5];[?global.cwic_fx_v12|0]"'),
        "}",
        "",
    ])
    actions = "\n".join([
        "# Generated by _tools/stock_market/fixture.py. A test fixture: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        *("\t\t\t" + line for line in fixture_content.disabled_case()),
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
    return {
        "descriptor.mod": DESCRIPTOR,
        "common/scripted_effects/zz_cwic_stock_fixture_effects.txt": "\n".join(effects),
        "common/on_actions/zz_cwic_stock_fixture_on_actions.txt": actions,
    }


# --- Reading the log ---------------------------------------------------------------

def read_log(path):
    """The fixture's lines, split by part."""
    parts = {"": []}
    current = ""
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"(CWIC_(?:FX|CLICK|LINK|MKT|MKT_K|MKT_END|MKT_SEED|MKT_MIGRATED|MKT_CLOSED);.*)$", line)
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


def compare_endings(logged, endings, name, report):
    """The CWIC_MKT_END lines: the week, the slot and the last price of every listing that ended."""
    got = [counts(fields[1:]) for fields in logged if fields[0] == "CWIC_MKT_END"]
    want = [[week * ONE, slot * ONE, price] for week, slot, price, _paid in endings]
    report.add(name, bool(want) and got == want, f"game {got}; reference {want}" if got != want else f"{len(got)} endings")


def check_orders(market, lines, report):
    names = slot_names(market)
    economy = next(fields for fields in lines if fields[1] == "economy")
    day, gdp, debt = int(economy[2]), fp.raw(economy[3]), fp.raw(economy[4])
    limit = fp.multiply(gdp, er.gdp_limit_factor(market)) if gdp > 0 else 0
    book = er.Portfolio(fp.raw(START_CASH), OLD_SLOTS)
    prices, lots_out, results = {}, [0] * OLD_SLOTS, {}
    received = [fields for fields in lines if fields[1] == "order"]
    in_default, wrong, position = False, [], 0

    def trade(label, slot, lots, price):
        nonlocal position
        rate = er.fee_rate(market, names[slot], day, lots > 0)
        code, fill = book.order(slot, lots, price, rate, fp.raw("20"), limit, er.float_lots(market, names[slot]),
                                lots_out[slot], True, in_default)
        if code in (er.BOUGHT, er.SOLD):
            lots_out[slot] += lots
        done = code in (er.BOUGHT, er.SOLD)
        expected = [slot * ONE, code * ONE, abs(lots) * ONE, price, fill.fee if done else 0, book.lots[slot] * ONE,
                    book.cost[slot], book.cost_total, fp.divide(abs(fill.cash), er.THOUSAND) if done else 0, book.cash,
                    book.realised, book.fees, lots_out[slot] * ONE]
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
    report.add("multi-lot buy and sell",
               results.get("buy5") == er.BOUGHT and results.get("sell2") == er.SOLD and results.get("buy25") == er.BOUGHT)
    report.add("exact cash over 100 orders", not wrong and sum(1 for label in results if label.startswith("round trip")) == 100)
    no_loan = next((fields for fields in lines if fields[1] == "no_loan"), None)
    report.add("a fund short of cash buys nothing, and neither the treasury nor a lender pays for it",
               results.get("buy_without_cash") == er.NO_CASH and results.get("buy_with_no_cash") == er.NO_CASH
               and no_loan is not None and fp.raw(no_loan[2]) == debt and no_loan[3] == economy[5]
               and fp.raw(no_loan[4]) == fp.raw(TREASURY),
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
               and results.get("sell_over_gdp_cap") == er.SOLD and results.get("buy_huge") == er.TOO_LARGE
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
    old = [asset for asset in engine.assets if asset.slot < OLD_SLOTS]  # The later slots open the same day.
    for asset in old:
        asset.prior_close = quotes[asset.slot] * ONE
        engine.migrate(asset, quotes[asset.slot] * ONE)
    states = [fields for fields in lines if fields[1] == "migrated"]
    # The old lots become new ones at their value, what is left over is paid back, and engine 5 pays out the rest.
    lots = [LEGACY_LOTS.get(slot, 0) for slot in range(len(quotes))]
    unlisted = {a.slot for a in old if not a.listed(engine.day)}
    k, prices = engine.read_k(engine.week), [q * ONE for q in quotes]
    lots, cost, _, whole, part = er.migrate_lots(lots, [n * q for n, q in zip(lots, prices)], prices, k, unlisted)
    rest, _, _ = er.close_book(lots, cost, [], prices, k, part)
    for slot in unlisted:
        engine.by_slot[slot].quote = 0
    expected = [state_fields(asset, 0) for asset in old]
    wrong = [(got, want) for got, want in zip(states, expected) if counts(got[2:]) != want]
    costs = {int(fields[2]): fp.raw(fields[3]) for fields in lines if fields[1] == "migrated_cost"}
    total = next((fields for fields in lines if fields[1] == "migrated_cost_total"), ["", "", "-1", "0"])
    paid = fp.add(fp.divide(whole, er.THOUSAND), fp.divide(rest, er.THOUSAND))
    cost_ok = (costs == dict.fromkeys(LEGACY_LOTS, 0) and fp.raw(total[2]) == 0 and total[3] == str(er.ENGINE)
               and fp.raw(total[4]) == fp.add(fp.raw(TREASURY), paid))
    detail = f"{len(states)} assets"
    if wrong:
        detail += "; game " + ";".join(wrong[0][0][2:]) + " reference " + ";".join(fp.show(v, 5) for v in wrong[0][1])
    report.add("old-save migration: state and seeds, and the holdings paid out at their value", len(states) == len(expected) and not wrong and cost_ok, detail)
    engine.run(MIGRATION_DAY, MIGRATION_END)
    weeks = compare_weeks(lines, engine.records, "old-save migration: the following weeks", report)
    if weeks:
        first, last = fp.raw(weeks[0][7]), fp.raw(next(fields for fields in reversed(weeks) if fields[3] == "0")[7])
        report.add("old-save migration: the gap to the record fades", abs(last) < abs(first),
                   f"passing factor of slot 0 from {fp.show(first, 5)} to {fp.show(last, 5)}")
        report.add("old-save migration: the later slots are quoted from the first Monday",
                   {int(fields[3]) for fields in weeks} >= set(slot_names(market)) - {
                       asset.slot for asset in engine.assets if not asset.quote},
                   f"{len({fields[3] for fields in weeks})} slots")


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
    factors = [(int(fields[1]), fp.raw(fields[2])) for fields in lines if fields[0] == "CWIC_MKT_K"]
    report.add("weekly treasury conversion equals the reference", bool(factors) and factors == engine.k_records,
               f"{len(factors)} archived conversions")
    weeks = compare_weeks(lines, engine.records, "1949 to 1991: every weekly close equals the reference", report)
    compare_endings(lines, engine.endings, "1949 to 1991: three listings end, once each, at the reference's last price", report)
    for asset in engine.assets:
        if asset.listed_until is not None:
            last = [int(fields[1]) for fields in weeks if int(fields[3]) == asset.slot][-1:]
            report.add(f"{names[asset.slot]}: no price after the week of its last trading day",
                       last == [(asset.listed_until - 1 - er.EPOCH_GAME_DAY) // 7], f"last week {last}")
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
                   len(rows) == len(expected) and all(int(fields[2]) == thursday and fp.raw(fields[4]) == expected[int(fields[3])].close
                                                   for fields in rows), f"{len(rows)} lines, day {thursday}")
    anchors = {asset.slot: set(asset.path.anchors) for asset in engine.assets}
    off = [fields for fields in weeks if int(fields[1]) in anchors[int(fields[3])] and fp.raw(fields[6]) != 0]
    report.add("no deviation in any sourced week", weeks and not off, f"{len(off)} sourced weeks with a deviation")
    for asset in engine.assets:
        if asset.base is None:
            continue
        # A company share: the level the game composes from its exchange's stretch and its own ratio.
        rows = [fields for fields in weeks if int(fields[3]) == asset.slot]
        composed = all(fp.raw(fields[5]) == asset.path.level(int(fields[1])) for fields in rows)
        opened = bool(rows) and (asset.listed_from <= game_day(RUN_START) or asset.listed_from <= int(rows[0][2]) < asset.listed_from + 7)
        # A published close is quoted as printed while no switch above has moved the share's factors.
        closes = [fields for fields in rows
                  if int(fields[1]) in asset.path.closes and fp.raw(fields[7]) == 0 and fp.raw(fields[8]) == ONE]
        met = all(fp.raw(fields[4]) == er.round_price(asset.path.closes[int(fields[1])]) for fields in closes)
        report.add(f"{names[asset.slot]}: its exchange's record times its ratio in every week, and its published closes",
                   opened and composed and closes and met,
                   f"{len(rows)} weeks from day {rows[0][2] if rows else 'none'}, {len(closes)} published closes with neutral factors")
    quiet = [fields for fields in weeks if week_of(date(1985, 1, 7)) <= int(fields[1]) < week_of(date(1986, 1, 6))]
    report.add("record-only prices: no deviation while the switch is on",
               quiet and all(fp.raw(fields[6]) == 0 for fields in quiet), f"{len(quiet)} lines in 1985")
    war = week_of(date(1962, 10, 22))
    before = {int(fields[3]): fp.raw(fields[8]) for fields in weeks if int(fields[1]) == war - 1}
    struck = [fields for fields in weeks if int(fields[1]) == war]
    after = [fields for fields in weeks if int(fields[1]) == war + 1]
    share = fp.raw(str(market.catalog["engine"]["shocks"]["world_war"]["persistent"]))
    report.add("world war strikes every asset, once",
               len(struck) == len(before) and len(before) > 0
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
    expected = [state_fields(asset, 0) for asset in engine.assets if asset.slot < OLD_SLOTS]
    wrong = [(got, want) for got, want in zip(states, expected) if counts(got[2:]) != want]
    week = week_of(LATE_START) - 1
    at_history = all(fp.raw(fields[14]) == er.round_price(market.path(key).level(week))
                     for fields, key in zip(states, slot_names(market).values()))
    detail = ", ".join(f"{fields[2]}:{fields[14]}" for fields in states)
    if wrong:
        detail = "game " + ";".join(wrong[0][0][2:]) + " reference " + ";".join(fp.show(v, 5) for v in wrong[0][1])
    report.add("a 1980 start opens at the historical levels", len(states) == len(expected) and not wrong and at_history, detail)
    engine.run(LATE_START + timedelta(days=1), LATE_END)
    compare_weeks(lines, engine.records, "a 1980 start: its first week", report)


def check_views(market, lines, report):
    clicks = [row[1] for row in lines if row[0] == "CWIC_CLICK"]
    report.add("the screen's views open one after the other", clicks == list(VIEW_CLICKS), ", ".join(clicks))


def check_closing(market, lines, report):
    k = er.Engine(market).read_k(week_of(CLOSE_DAY))
    slots = range(max(CLOSE_QUOTES) + 1)
    lots, cost = [CLOSE_LOTS.get(slot, (0, "0"))[0] for slot in slots], [fp.raw(CLOSE_LOTS.get(slot, (0, "0"))[1]) for slot in slots]
    options = [(slot, kind, fp.raw(strike), count, fp.raw(paid)) for slot, kind, strike, count, paid in CLOSE_OPTIONS]
    whole, gain, closed = er.close_book(lots, cost, options, [fp.raw(CLOSE_QUOTES[slot]) for slot in slots], k, fp.raw(CLOSE_CARRY))
    paid = fp.divide(whole, er.THOUSAND)
    want = [fp.add(fp.raw(TREASURY), paid), closed * ONE, fp.divide(gain, er.THOUSAND), paid, 0, 0, 0, 0, 0, er.ENGINE * ONE,
            *[0] * len(CLOSE_LOTS), *[4 * ONE] * len(CLOSE_LOTS)]
    rows = [(row[2], counts(row[3:])) for row in lines if row[:2] == ["CWIC_FX", "closed"]]
    report.add("a fourth-engine campaign: every share and option paid out once, books and queue empty",
               rows == [("once", want), ("again", want)], f"{closed} positions, {fp.show(paid, 3)} units" if len(rows) == 2 and rows[0][1] == want
               else f"game {rows}; reference {want}")
    report.add("a fourth-engine campaign: one line for the payout",
               [row[2:4] for row in lines if row[0] == "CWIC_MKT_CLOSED"][-1:] == [[str(closed), fp.show(paid, 3)]])


def check(path):
    market = MarketData()
    parts = read_log(path)
    report = Report()
    report.add("the fixture ran to its end", ["CWIC_FX", "complete"] in parts.get("", []))
    for name, function in (("A", check_orders), ("B", check_migration), ("C", check_run), ("D", check_late_start),
                           ("F", check_views), ("G", check_closing), ("H", check_pages),
                           ("I", fixture_content.check), ("J", fixture_links.check), ("K", fixture_ipo.check),
                           ("L", fixture_endings.check)):
        if name in parts:
            function(market, parts[name], report)
        else:
            report.add(f"part {name} is in the log", False)
    return report.show()


def check_disabled(path):
    lines = read_log(path).get("disabled", [])
    report = Report()
    for label, expected in [("disabled_read", [13, 0, 0]), ("disabled_shock", [13, 0, 0])]:
        rows = [counts(row[3:]) for row in lines if row[:3] == ["CWIC_FX", "api", label]]
        report.add("content API: " + label, rows == [[v * ONE for v in expected]])
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check", "check-disabled", "write-reload", "check-reload"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    args = parser.parse_args()
    if args.action == "check-reload":
        report = Report()
        decay = fp.raw(MarketData().catalog["engine"]["transient_decay"])
        fixture_content.check_reload(Path(args.path), report, decay)
        if not report.show():
            sys.exit(1)
    elif args.action in ("write", "write-reload"):
        files = render(MarketData()) if args.action == "write" else fixture_content.reload_files(DESCRIPTOR)
        for name, text in files.items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text.encode("utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not (check_disabled if args.action == "check-disabled" else check)(args.path):
        sys.exit(1)


if __name__ == "__main__":
    main()
