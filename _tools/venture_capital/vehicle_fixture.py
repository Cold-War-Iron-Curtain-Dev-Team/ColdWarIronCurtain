"""A test mod that takes the sponsor's vehicles through their steps inside the game, and the check of what it logged.

  vehicle_fixture.py write <folder>      write the test mod (a fixture: not part of the mod)
  vehicle_fixture.py check <game.log>    compare the game's lines with vehicle_reference.Fund

The test mod runs once, on the first day the vehicles' book exists, in the scope of the United States. The steps
do not ask whose vehicle is whose (the script does not either), so the vehicles it uses (SLOTS: the first sample's
three, West Germany's guarantee and Israel's Yozma) run in that one country. After every step it logs every cell of
each of them (vehicle_reference.Fund.CELLS), the treasury and the module's carry:
  A  enacting, and the yearly settlement with a money scale that changes every year and is never round: a licensed
     vehicle takes what the sponsor's ledger lent, a year the treasury cannot pay leaves a state body unpaid,
     top-ups up to the most, a partner's first full year;
  M  mandates: set, refused a second time in a year, stage (first or second rounds), sectors, abroad;
  P  two quarters of picks from a planted deal board (home and abroad, signals 1 to 3, stages 1 and 2, a covert
     issue, a closed hub, an offer gone, one dearer than any purse), each pick logged as it entered the module's
     positions;
  C  stakes closed at a gain and at a loss, straight through the vehicles' step;
  R  the decision points without their events: a failing company taken over, a takeover the treasury cannot pay
     (it fails), and two companies let fail, through the module's own archive;
  H  cash held for trade bills: one trade order is planted in the country's own order arrays, so that the
     economy's own routine (cwic_trade_held) finds nearly the whole treasury held; the free cash and the two
     triggers are logged, a year the treasury could pay many times over is left unpaid, a charge is paid as far
     as the free cash goes and the rest owed; the order is taken out again, the rest is collected and the year
     is paid. The planted order never outlives the fixture's own step;
  W  a vehicle wound down, its unspent money back in the treasury, and the settlements after;
  G  the two other kinds. A guarantee: private money drawn at the settlements with no charge on the treasury, a
     larger sum, a loss the treasury pays its share of, a gain that costs nothing, a loss it cannot pay, the
     wind-down (none of the unspent money is the state's) and a loss paid while it runs off. A partner with
     one commitment whose managers hold an option: the year it is set up pays nothing, a year the treasury
     cannot pay loses that year's part, a larger commitment is asked for and its next part called, and the
     parts after it only as far as the fund lacks money (every settlement calls only what a vehicle lacks); a
     stake closed at a gain, the years the option runs, and the settlement of its last year, when the managers buy the state's share at
     cost and interest before any money goes in; after that a gain brings the state nothing, the fund still
     takes a mandate and picks from a third planted board, and cannot be wound down.
What the economy already held for the country's real trade bills is read first (the seat line) and given to the
reference, so the comparison is exact whatever the campaign holds.
The real deal board, the hubs' openings, the money scale, the sponsor's lent year, the treasury and the carry are
put back afterwards, and the planted positions removed through the module's own step (their lines stay in the
module's record: a test mod's leavings). Then:
  T  the National Enterprise Board is put in force for the United States with some cash and a mandate no offer can
     meet, and the vehicles' stored year is put one back, so that the next day's pulse, on the game's own clock,
     settles a year: the day after, the fixture logs what the pulse made of it (AFTER).
Nothing else differs from the mod's own files.
"""
import argparse
import re
import sys
from pathlib import Path

import build_vehicles as bv
import fixedpoint as fp
import vehicle_reference as vr

ONE = fp.SCALE
MARKER = "CWIC_VFFX;complete"
AFTER = "CWIC_VFFX;after"
TAG = "USA"
DESCRIPTOR = 'name="CWIC Vehicle Fixture"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n'
COURSE_CASH, SHORT = "5000", "0.0001"
UID0 = 990000              # planted uids are above this: the module's own never reach it
WEEK = 100                 # any week of a campaign: planted offers stand until 99999, one is gone (-1)
HUBS, CLOSED = 15, 3       # the hubs' openings while the board is planted: hub 3 is closed
DEAL_ARRAYS = ("uid", "until", "id", "hub", "sector", "tag", "stage", "quality", "signal", "bubble", "usd")
SAVED = ("global.cwic_stock_k", "global.cwic_fv_k", "currentMoney", "cwic_vc_carry", "cwic_sp_y_year", "cwic_sp_y_lent",
         "cwic_vc_active_cost_total", "cwic_vc_cnt_wo", "cwic_vc_closed_count", "cwic_vc_last_result", "cwic_fin_owed")
T_CASH = "1234.56789"
# One trade order as the economy keeps it (IC_Trade_Scripted_Effects.txt appends and removes these arrays together).
# Not yet dispatched, no freight: cwic_trade_held holds quantity x price / 1000 for it. At a price of 1,000 that is
# the quantity, and the quantity planted is all the treasury's free cash but the short sum, whatever the campaign
# already holds for its own bills.
TRQ_ARRAYS = ("id", "seller", "item", "qty", "price", "prom", "resid", "src", "class", "dlv", "due", "snt", "dsp", "prm",
              "los", "rte", "frt", "frs", "age")
HELD_PRICE = "1000"
TRQ_VALUES = {"id": 99999999, "qty": "cwic_vffx_q", "price": HELD_PRICE, "dlv": -1}


def scale(year):
    """A money scale that changes every year and is never a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


# --- The planted boards ------------------------------------------------------------------------------------------
# (uid offset, catalogue id, hub, sector, tag, stage, signal, usd, until). Hub 0 is the United States' own.
BOARD_ONE = (
    (1, 101, 0, 0, 0, 1, "3", "2.5", 99999),      # home, strong
    (2, 102, 0, 1, 0, 2, "1", "1.2", 99999),      # home, weak: a private manager passes it over, a state board not
    (3, 103, 1, 1, 0, 1, "3", "1.7", 99999),      # abroad, strong
    (4, 104, 2, 4, 0, 2, "2", "0.9", 99999),      # abroad, middling: under every bar
    (5, 105, CLOSED, 2, 0, 1, "3", "1", 99999),   # a closed hub
    (6, 106, 0, 3, 2, 1, "3", "1", 99999),        # covert: never
    (7, 107, 0, 5, 0, 1, "2", "1", -1),           # gone
    (8, 108, 0, 2, 0, 2, "2", "9000", 99999),     # dearer than any purse
    (9, 109, 0, 5, 0, 1, "2", "3.3", 99999),
    (10, 110, 1, 1, 0, 2, "3", "2.2", 99999),
)
BOARD_TWO = (
    (1, 101, 0, 0, 0, 1, "3", "2.5", 99999),      # held already
    (11, 111, 0, 3, 0, 2, "2", "1.9", 99999),
    (12, 112, 4, 1, 0, 1, "3", "0.75", 99999),
    (13, 113, 1, 4, 0, 2, "3", "1.1", 99999),
    (14, 114, 0, 0, 0, 1, "1", "0.6", 99999),
)
BOARD_THREE = (
    (21, 115, 0, 2, 0, 1, "3", "40", 99999),      # home, strong and dear
    (22, 116, 1, 3, 0, 2, "3", "1.4", 99999),     # abroad, strong
    (23, 117, 0, 4, 0, 1, "2", "0.8", 99999),     # home, middling
)
BOARDS = {"one": BOARD_ONE, "two": BOARD_TWO, "three": BOARD_THREE}
# The vehicles the fixture uses, by slot, and what each must be in the pack.
SLOTS = (0, 1, 2, 3, 5)
USES = {0: ("sbic", "licensed"), 1: ("neb", "state_body"), 2: ("ukhtf", "partner"), 3: ("wfg", "guarantee"), 5: ("yozma", "partner")}
GUAR, OPTION = 3, 5


def deals(name):
    return [vr.Deal(UID0 + n, stage, sector, hub, signal, usd, tag=tag, until=until, open_hub=hub != CLOSED, mine=hub == 0)
            for n, _, hub, sector, tag, stage, signal, usd, until in BOARDS[name]]


# --- The parts, as steps ------------------------------------------------------------------------------------------
# ("cash", text) ("scale", raw) ("lent", year, text) ("enact", slot, year) ("settle", year) ("top", slot)
# ("wind", slot) ("mandate", slot, year, stage, sec_a, sec_b, abroad) ("board", name) ("pick",)
# ("close", slot, payout text, cost text) ("rescue", fund) ("fail", fund) ("hold",) ("unhold",) ("free", cost text)
# ("charge", cost text) ("collect",). Every step is followed by its lines.

def part_a():
    return [("cash", COURSE_CASH), ("scale", scale(1976)),
            ("enact", 0, 1975), ("enact", 1, 1975), ("enact", 2, 1999), ("enact", 1, 1976),
            ("lent", 1976, "41.73519"), ("settle", 1976),
            ("scale", scale(1977)), ("top", 1), ("lent", 1977, "38.10007"), ("settle", 1977),
            ("scale", scale(1978)), ("cash", SHORT), ("settle", 1978),
            ("scale", scale(1979)), ("cash", COURSE_CASH), ("top", 1), ("top", 1), ("top", 1), ("settle", 1979),
            ("scale", scale(2000)), ("settle", 2000), ("scale", scale(1979))]


def part_m():
    return [("mandate", 1, 1979, 1, 0, 0, 0), ("mandate", 1, 1979, 2, 0, 0, 1), ("mandate", 2, 1979, 2, 2, 5, 1),
            ("mandate", 0, 1979, 0, 0, 0, 1)]


def part_p():
    return [("board", "one"), ("pick",), ("mandate", 1, 1980, 0, 0, 0, 1), ("scale", scale(1980)),
            ("board", "two"), ("pick",)]


def part_c():
    return [("close", 1, "150.12345", "60.5"), ("close", 1, "10.2", "48.77777"), ("close", 2, "400.4", "55.55555"),
            ("close", 0, "99.9", "61.3")]


def part_r():
    return [("rescue", 2), ("cash", SHORT), ("rescue", 2), ("cash", COURSE_CASH), ("fail", 3), ("fail", 1), ("fail", 2)]


def part_h():
    return [("hold",), ("free", "0.5"), ("settle", 1980), ("charge", "0.4"),
            ("unhold",), ("free", "0.5"), ("collect",), ("settle", 1980)]


def part_w():
    return [("wind", 1), ("wind", 1), ("scale", scale(1981)), ("settle", 1981), ("scale", scale(2001)), ("settle", 2001)]


def part_g():
    return [("cash", COURSE_CASH), ("scale", scale(1976)),
            ("enact", GUAR, 1975), ("settle", 1975), ("settle", 1976),
            ("scale", scale(1977)), ("top", GUAR), ("settle", 1977),
            ("close", GUAR, "1.5", "9.25"), ("close", GUAR, "12", "4"),
            ("cash", SHORT), ("close", GUAR, "0", "800"), ("cash", COURSE_CASH),
            ("wind", GUAR), ("close", GUAR, "0", "2.5"),
            ("scale", scale(1994)), ("enact", OPTION, 1993), ("settle", 1993),
            ("cash", SHORT), ("settle", 1994), ("cash", COURSE_CASH), ("top", OPTION),
            ("scale", scale(1995)), ("settle", 1995),
            # A dearer dollar (any scale above the last will do): the part makes good the fee and the rise, no more.
            ("scale", scale(1993)), ("settle", 1996), ("close", OPTION, "300", "100"),
            ("scale", scale(1997)), ("settle", 1997), ("scale", scale(1998)), ("settle", 1998),     # flush with the gain: nothing called
            ("close", OPTION, "500", "100"), ("mandate", OPTION, 1999, 0, 0, 0, 1),
            ("board", "three"), ("pick",), ("wind", OPTION)]


PARTS = (("A", part_a), ("M", part_m), ("P", part_p), ("C", part_c), ("R", part_r), ("H", part_h), ("W", part_w), ("G", part_g))
TITLES = {
    "A": "A: enacting, and the yearly settlement: lent money, an unpaid year, top-ups, a partner's first year",
    "M": "M: a mandate is set once a year: stage, sectors, abroad",
    "P": "P: two quarters of picks from a planted board, each as it entered the module's positions",
    "C": "C: stakes closed at a gain and at a loss",
    "R": "R: a company taken over, a takeover the treasury cannot pay, companies let fail",
    "H": "H: cash held for trade bills is not spent: free cash, the triggers, an unpaid year, a charge owed and collected",
    "W": "W: a vehicle wound down, and the settlements after",
    "G": "G: a guarantee (private money, claims paid and unpaid, wound down) and the managers' option on a partner",
}


QUIET = ("cash", "scale", "lent", "board", "hold", "unhold", "free")     # steps that are not followed by every cell


# --- The steps as script ------------------------------------------------------------------------------------------

def call(effect, **temps):
    return [f"set_temp_variable = {{ cwic_fv_{name} = {value} }}" for name, value in temps.items()] + [f"{effect} = yes"]


def shown(names, digits=5):
    lines = [f"set_variable = {{ global.cwic_vffx_{index} = {name} }}" for index, name in enumerate(names)]
    return lines, ";".join(f"[?global.cwic_vffx_{index}|{digits}]" for index in range(len(names)))


def state_lines(slots):
    lines = []
    for slot in slots:
        copies, text = shown([f"cwic_fv_{cell}^{slot}" for cell in vr.Fund.CELLS])
        lines += [*copies, f'log = "CWIC_VFFX;cells;{slot};{text}"']
    copies, text = shown(["currentMoney", "cwic_vc_carry"])
    return [*lines, *copies, f'log = "CWIC_VFFX;purse;{text}"']


def find(fund, into="cwic_vc_pi"):
    """The first planted position held by fund (vehicle + 1) -> into, and cwic_vffx_found."""
    return ["set_temp_variable = { cwic_vffx_found = 0 }",
            f"set_temp_variable = {{ {into} = -1 }}",
            "for_loop_effect = {",
            "\tend = cwic_vc_pos_uid^num",
            "\tvalue = i",
            "\tbreak = cwic_vffx_found",
            "\tif = {",
            f"\t\tlimit = {{ check_variable = {{ cwic_vc_pos_fund^i = {fund} }} check_variable = {{ cwic_vc_pos_uid^i > {UID0} }} }}",
            f"\t\tset_temp_variable = {{ {into} = i }}",
            "\t\tset_temp_variable = { cwic_vffx_found = 1 }",
            "\t}",
            "}"]


def script(steps, slots):
    lines = []
    for step in steps:
        kind = step[0]
        if kind == "cash":
            lines.append(f"set_variable = {{ currentMoney = {step[1]} }}")
        elif kind == "scale":
            lines += [f"set_variable = {{ global.cwic_fv_k = {bv.num(step[1])} }}",
                      f"set_variable = {{ global.cwic_stock_k = {bv.num(step[1])} }}"]
        elif kind == "lent":
            lines += [f"set_variable = {{ cwic_sp_y_year = {step[1]} }}", f"set_variable = {{ cwic_sp_y_lent = {step[2]} }}"]
        elif kind == "enact":
            lines += call("cwic_fv_enact", s=step[1], enact_year=step[2])
        elif kind == "settle":
            lines += call("cwic_fv_settle_year", year=step[1]) + ["cwic_fv_sync = yes"]
        elif kind == "top":
            lines += call("cwic_fv_top_up", s=step[1])
        elif kind == "wind":
            lines += call("cwic_fv_wind_down", s=step[1])
        elif kind == "mandate":
            _, slot, year, stage, sec_a, sec_b, abroad = step
            lines += call("cwic_fv_set_mandate", s=slot, year=year, new_stage=stage, new_sec_a=sec_a, new_sec_b=sec_b, new_abroad=abroad)
            lines += ["set_variable = { global.cwic_vffx_ok = cwic_fv_set_ok }", f'log = "CWIC_VFFX;mandate;{slot};[?global.cwic_vffx_ok|0]"']
        elif kind == "board":
            lines += [f"clear_array = global.cwic_vc_deal_{name}" for name in DEAL_ARRAYS]
            for n, cid, hub, sector, tag, stage, signal, usd, until in BOARDS[step[1]]:
                values = {"uid": UID0 + n, "until": until, "id": cid, "hub": hub, "sector": sector, "tag": tag, "stage": stage,
                          "quality": 2, "signal": signal, "bubble": 0, "usd": usd}
                lines += [f"add_to_array = {{ global.cwic_vc_deal_{name} = {values[name]} }}" for name in DEAL_ARRAYS]
            lines.append("clear_array = global.cwic_vc_hub_open")
            lines += [f"add_to_array = {{ global.cwic_vc_hub_open = {0 if hub == CLOSED else 1} }}" for hub in range(HUBS)]
        elif kind == "pick":
            lines += ["set_temp_variable = { cwic_vffx_n0 = cwic_vc_pos_uid^num }", "cwic_fv_pick_quarter = yes",
                      "for_loop_effect = {", "\tstart = cwic_vffx_n0", "\tend = cwic_vc_pos_uid^num", "\tvalue = i"]
            copies, text = shown(["cwic_vc_pos_uid^i", "cwic_vc_pos_fund^i", "cwic_vc_pos_cost^i"])
            lines += ["\t" + line for line in copies] + [f'\tlog = "CWIC_VFFX;pick;{text}"', "}"]
        elif kind == "close":
            lines += [f"set_temp_variable = {{ cwic_fv_s = {step[1]} }}", f"set_temp_variable = {{ cwic_fv_cost = {step[3]} }}",
                      f"set_temp_variable = {{ cwic_vc_payout_th = {step[2]} }}", "cwic_fv_close_stake = yes", "cwic_fv_sync = yes"]
        elif kind == "rescue":
            lines += find(step[1])
            lines += ["if = {", "\tlimit = { check_variable = { cwic_vffx_found = 1 } }",
                      "\tset_variable = { global.cwic_vffx_uid = cwic_vc_pos_uid^cwic_vc_pi }",
                      "\tset_variable = { cwic_fv_ask_price = { value = cwic_vc_pos_cost^cwic_vc_pi multiply = global.cwic_fv_rescue_share } }",
                      "\tcwic_fv_rescue = yes",
                      "\tset_variable = { global.cwic_vffx_ok = cwic_fv_paid_ok }",
                      '\tlog = "CWIC_VFFX;rescue;1;[?global.cwic_vffx_uid|0];[?global.cwic_vffx_ok|0]"',
                      "\tset_temp_variable = { cwic_vffx_found = 0 }",
                      "\tfor_loop_effect = {", "\t\tend = cwic_vc_pos_uid^num", "\t\tvalue = i", "\t\tbreak = cwic_vffx_found",
                      "\t\tif = {", "\t\t\tlimit = { check_variable = { cwic_vc_pos_uid^i = global.cwic_vffx_uid } }",
                      "\t\t\tset_temp_variable = { cwic_vffx_found = 1 }",
                      "\t\t\tset_variable = { global.cwic_vffx_fund = cwic_vc_pos_fund^i }",
                      "\t\t\tset_variable = { global.cwic_vffx_cost = cwic_vc_pos_cost^i }",
                      "\t\t}", "\t}",
                      "\tif = {", "\t\tlimit = { check_variable = { cwic_vffx_found = 1 } }",
                      '\t\tlog = "CWIC_VFFX;own;1;[?global.cwic_vffx_fund|0];[?global.cwic_vffx_cost|5]"', "\t}",
                      '\telse = { log = "CWIC_VFFX;own;0" }',
                      "}",
                      'else = { log = "CWIC_VFFX;rescue;0" }']
        elif kind == "fail":
            lines += find(step[1])
            lines += ["if = {", "\tlimit = { check_variable = { cwic_vffx_found = 1 } }",
                      "\tset_variable = { global.cwic_vffx_uid = cwic_vc_pos_uid^cwic_vc_pi }",
                      "\tcwic_fv_let_fail = yes",
                      '\tlog = "CWIC_VFFX;fail;1;[?global.cwic_vffx_uid|0]"',
                      "}",
                      'else = { log = "CWIC_VFFX;fail;0" }']
        elif kind == "hold":
            lines += ["set_variable = { global.cwic_vffx_trq = cwic_trq_id^num }",
                      f"set_temp_variable = {{ cwic_vffx_q = {{ value = currentMoney subtract = global.cwic_vffx_h subtract = {SHORT} }} }}"]
            lines += [f"add_to_array = {{ cwic_trq_{name} = {TRQ_VALUES.get(name, 0)} }}" for name in TRQ_ARRAYS]
        elif kind == "unhold":
            lines += [f"remove_from_array = {{ array = cwic_trq_{name} index = global.cwic_vffx_trq }}" for name in TRQ_ARRAYS]
        elif kind == "free":
            lines += ["cwic_fin_keep_held = yes",
                      "set_variable = { global.cwic_vffx_0 = cwic_fin_held }",
                      "set_variable = { global.cwic_vffx_1 = cwic_fin_free }",
                      f"set_temp_variable = {{ cwic_fin_cost = {step[1]} }}",
                      "set_variable = { global.cwic_vffx_2 = 0 }",
                      "if = { limit = { cwic_fin_can_spend = yes } set_variable = { global.cwic_vffx_2 = 1 } }",
                      "set_variable = { global.cwic_vffx_3 = 0 }",
                      "if = { limit = { cwic_fin_has_free_cash = yes } set_variable = { global.cwic_vffx_3 = 1 } }",
                      'log = "CWIC_VFFX;free;[?global.cwic_vffx_0|5];[?global.cwic_vffx_1|5];[?global.cwic_vffx_2|0];[?global.cwic_vffx_3|0]"']
        elif kind in ("charge", "collect"):
            if kind == "charge":
                lines += [f"set_temp_variable = {{ cwic_fin_cost = {step[1]} }}", "cwic_fin_charge = yes"]
            else:
                lines.append("cwic_fin_collect = yes")
            lines += ["set_variable = { global.cwic_vffx_0 = cwic_fin_owed }", 'log = "CWIC_VFFX;owed;[?global.cwic_vffx_0|5]"']
        else:
            raise ValueError(kind)
        if kind not in QUIET:
            lines += state_lines(slots)
    return lines


def render(pack):
    found = {v.slot: (v.key, v.kind) for v in vr.vehicles(pack)}
    assert all(found.get(slot) == USES[slot] for slot in SLOTS), "the fixture's vehicles are not where it expects them"
    assert found and vr.vehicles(pack)[OPTION].option > 0, "the fixture's partner has no option"
    slots = list(SLOTS)
    cells = [f"cwic_fv_{cell}" for cell in vr.Fund.CELLS]
    effects = [
        "# Generated by _tools/venture_capital/vehicle_fixture.py. A test fixture: not part of the mod.",
        "",
        "# No vehicle enacted, nothing in them.",
        "cwic_vffx_reset = {",
        *(f"\tclear_array = {name}" for name in cells),
        "\tcwic_fv_ensure = yes",
        "\tcwic_fv_sync = yes",
        "}",
        "",
        "# The planted positions out of the module, through its own step (each is archived).",
        "cwic_vffx_clean = {",
        "\tset_temp_variable = { cwic_vffx_done = 0 }",
        "\tfor_loop_effect = {",
        "\t\tend = 64",
        "\t\tvalue = n",
        "\t\tbreak = cwic_vffx_done",
        "\t\tset_temp_variable = { cwic_vffx_hit = 0 }",
        "\t\tfor_loop_effect = {",
        "\t\t\tend = cwic_vc_pos_uid^num",
        "\t\t\tvalue = i",
        "\t\t\tbreak = cwic_vffx_hit",
        "\t\t\tif = {",
        f"\t\t\t\tlimit = {{ check_variable = {{ cwic_vc_pos_uid^i > {UID0} }} }}",
        "\t\t\t\tset_temp_variable = { cwic_vc_rem_idx = i }",
        "\t\t\t\tset_temp_variable = { cwic_vffx_hit = 1 }",
        "\t\t\t}",
        "\t\t}",
        "\t\tif = {",
        "\t\t\tlimit = { check_variable = { cwic_vffx_hit = 1 } }",
        "\t\t\tset_temp_variable = { cwic_vc_payout_th = 0 }",
        "\t\t\tset_temp_variable = { cwic_vc_reason = 4 }",
        "\t\t\tcwic_vc_remove_position = yes",
        "\t\t}",
        "\t\telse = { set_temp_variable = { cwic_vffx_done = 1 } }",
        "\t}",
        "}",
        "",
        "cwic_vffx_run = {",
        *(f"\tset_variable = {{ global.cwic_vffx_was_{index} = {name} }}" for index, name in enumerate(SAVED)),
    ]
    # The real board and the hubs' openings, kept to be put back.
    for name in (*(f"cwic_vc_deal_{a}" for a in DEAL_ARRAYS), "cwic_vc_hub_open"):
        effects += [f"\tclear_array = global.cwic_vffx_keep_{name}",
                    "\tfor_loop_effect = {", f"\t\tend = global.{name}^num", "\t\tvalue = i",
                    f"\t\tset_temp_variable = {{ cwic_vffx_x = global.{name}^i }}",
                    f"\t\tadd_to_array = {{ global.cwic_vffx_keep_{name} = cwic_vffx_x }}", "\t}"]
    effects += ["\t# What the economy holds for the country's own trade bills, for the reference.",
                "\tcwic_fin_keep_held = yes",
                "\tset_variable = { global.cwic_vffx_h = cwic_fin_held }",
                '\tlog = "CWIC_VFFX;seat;[?global.cwic_stock_k|5];[?global.cwic_fv_k|5];[?currentMoney|5];[?global.year|0];[?cwic_vc_carry|5];[?global.cwic_vffx_h|5]"',
                "\tset_variable = { cwic_vc_carry = 0 }", ""]
    effects += ['\tlog = "CWIC_VFFX;begin;0"', "\tcwic_vffx_reset = yes", *("\t" + line for line in state_lines(slots)), '\tlog = "CWIC_VFFX;end;0"', ""]
    for name, part in PARTS:
        effects += [f'\tlog = "CWIC_VFFX;begin;{name}"', *("\t" + line for line in script(part(), slots)), f'\tlog = "CWIC_VFFX;end;{name}"', ""]
    effects += ["\t# S. The planted positions out, the board, the scale, the treasury and the rest as they were, no vehicle.",
                "\tcwic_vffx_clean = yes"]
    for name in (*(f"cwic_vc_deal_{a}" for a in DEAL_ARRAYS), "cwic_vc_hub_open"):
        effects += [f"\tclear_array = global.{name}",
                    "\tfor_loop_effect = {", f"\t\tend = global.cwic_vffx_keep_{name}^num", "\t\tvalue = i",
                    f"\t\tset_temp_variable = {{ cwic_vffx_x = global.cwic_vffx_keep_{name}^i }}",
                    f"\t\tadd_to_array = {{ global.{name} = cwic_vffx_x }}", "\t}"]
    effects += [*(f"\tset_variable = {{ {name} = global.cwic_vffx_was_{index} }}" for index, name in enumerate(SAVED)),
                "\tcwic_vffx_reset = yes",
                "",
                "\t# T. The National Enterprise Board in force, with cash and a mandate no offer meets (sector 7), and the",
                "\t# stored year put one back: tomorrow's pulse meets a new year and must settle the year before.",
                "\tset_temp_variable = { cwic_fv_s = 1 }",
                "\tset_temp_variable = { cwic_fv_enact_year = { value = global.year subtract = 3 } }",
                "\tcwic_fv_enact = yes",
                f"\tset_variable = {{ cwic_fv_cash^1 = {T_CASH} }}",
                "\tset_variable = { cwic_fv_sec_a^1 = 7 }",
                "\tset_variable = { global.cwic_fv_year = global.year }",
                "\tsubtract_from_variable = { global.cwic_fv_year = 1 }",
                "\tset_variable = { global.cwic_vffx_day = global.cwic_stock_day }"]
    copies, text = shown([f"cwic_fv_{cell}^1" for cell in vr.Fund.CELLS])
    effects += [*("\t" + line for line in copies), f'\tlog = "CWIC_VFFX;before;[?global.year|0];{text}"',
                f'\tlog = "{MARKER}"', "}", "",
                "# The day after: what the pulse made of the new year.",
                "cwic_vffx_after = {",
                *("\t" + line for line in copies),
                f'\tlog = "{AFTER};[?global.cwic_fv_year|0];[?global.year|0];[?global.cwic_fv_k|5];{text}"',
                "}", ""]
    actions = "\n".join([
        "# Generated by _tools/venture_capital/vehicle_fixture.py. A test fixture: not part of the mod.",
        "on_actions = {",
        "\ton_daily = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {TAG}",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_vffx_done }",
        f"\t\t\t\t\thas_country_flag = {bv.FLAG}",
        "\t\t\t\t\tcheck_variable = { global.cwic_stock_k > 0 }",
        "\t\t\t\t\tcheck_variable = { global.cwic_fv_picks > 0 }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_vffx_done",
        "\t\t\t\tcwic_vffx_run = yes",
        "\t\t\t}",
        "\t\t\tif = {",
        "\t\t\t\tlimit = {",
        f"\t\t\t\t\ttag = {TAG}",
        "\t\t\t\t\thas_global_flag = cwic_vffx_done",
        "\t\t\t\t\tNOT = { has_global_flag = cwic_vffx_after }",
        "\t\t\t\t\tNOT = { check_variable = { global.cwic_vffx_day = global.cwic_stock_day } }",
        "\t\t\t\t}",
        "\t\t\t\tset_global_flag = cwic_vffx_after",
        "\t\t\t\tcwic_vffx_after = yes",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    return {
        "descriptor.mod": DESCRIPTOR,
        "common/scripted_effects/zz_cwic_vehicle_fixture_effects.txt": "\n".join(effects),
        "common/on_actions/zz_cwic_vehicle_fixture_on_actions.txt": actions,
    }


# --- What the reference makes of the same steps --------------------------------------------------------------------

def cells_line(twin, slot):
    return ["CWIC_VFFX", "cells", str(slot), *(fp.show(getattr(twin, cell)[slot], 5) for cell in vr.Fund.CELLS)]


def state(twin):
    return [*(cells_line(twin, slot) for slot in SLOTS), ["CWIC_VFFX", "purse", fp.show(twin.money, 5), fp.show(twin.carry, 5)]]


class Course:
    """The twin and what the module would hold: the planted stakes in the order they entered, and the record."""

    def __init__(self, pack, money=0, held=0):
        self.pack = pack
        self.twin = vr.Fund(pack, money)
        self.twin.trade_held = self.held = held      # what the economy holds for the campaign's own trade bills
        self.owed = 0                                # cwic_fin_owed: what a charge could not take from free cash
        self.k = 0
        self.lent = (None, 0)
        self.board = []
        self.stakes = []           # [fund (vehicle + 1, or 0 when the state's own), uid, cost]
        self.record = set()
        self.rescue_share = vr.raw(pack["design"]["rescue"]["share_of_cost"])

    def first(self, fund):
        return next((stake for stake in self.stakes if stake[0] == fund), None)

    def lines(self, steps):
        twin, out = self.twin, []
        for step in steps:
            kind = step[0]
            if kind == "cash":
                twin.money = fp.raw(step[1])
            elif kind == "scale":
                self.k = step[1]
            elif kind == "lent":
                self.lent = (step[1], fp.raw(step[2]))
            elif kind == "board":
                self.board = deals(step[1])
            elif kind == "enact":
                twin.enact(step[1], step[2])
            elif kind == "settle":
                year = step[1]
                lent = fp.multiply(self.lent[1], self.k) if self.lent[0] == year else 0
                twin.settle(year, self.k, lent)
            elif kind == "top":
                twin.top_up(step[1])
            elif kind == "wind":
                twin.wind_down(step[1])
            elif kind == "mandate":
                ok = twin.set_mandate(*step[1:])
                out.append(["CWIC_VFFX", "mandate", str(step[1]), "1" if ok else "0"])
            elif kind == "pick":
                held = {stake[1] for stake in self.stakes} | self.record
                for slot, uid, ticket in twin.pick(self.board, self.k, WEEK, held):
                    self.stakes.append([slot + 1, uid, ticket])
                    out.append(["CWIC_VFFX", "pick", str(uid), str(slot + 1), fp.show(ticket, 5)])
            elif kind == "close":
                twin.close(step[1], fp.raw(step[2]), fp.raw(step[3]))
            elif kind == "rescue":
                stake = self.first(step[1])
                if stake is None:
                    out.append(["CWIC_VFFX", "rescue", "0"])
                else:
                    price = fp.multiply(stake[2], self.rescue_share)
                    ok = twin.pay(price)
                    twin.close(step[1] - 1, 0, stake[2])
                    out.append(["CWIC_VFFX", "rescue", "1", str(stake[1]), "1" if ok else "0"])
                    if ok:
                        stake[0], stake[2] = 0, price
                        out.append(["CWIC_VFFX", "own", "1", "0", fp.show(price, 5)])
                    else:
                        self.stakes.remove(stake)
                        self.record.add(stake[1])
                        out.append(["CWIC_VFFX", "own", "0"])
            elif kind == "fail":
                stake = self.first(step[1])
                if stake is None:
                    out.append(["CWIC_VFFX", "fail", "0"])
                else:
                    twin.close(step[1] - 1, 0, stake[2])
                    self.stakes.remove(stake)
                    self.record.add(stake[1])
                    out.append(["CWIC_VFFX", "fail", "1", str(stake[1])])
            elif kind == "hold":
                # cwic_trade_held, for an order not yet dispatched and without freight: quantity x price / 1000.
                planted = twin.money - self.held - fp.raw(SHORT)
                twin.trade_held = self.held + fp.divide(fp.multiply(planted, fp.raw(HELD_PRICE)), 1000 * ONE)
            elif kind == "unhold":
                twin.trade_held = self.held
            elif kind == "free":
                free = twin.free()
                out.append(["CWIC_VFFX", "free", fp.show(twin.trade_held, 5), fp.show(free, 5),
                            "1" if free > fp.raw(step[1]) else "0", "1" if free > 0 else "0"])
            elif kind in ("charge", "collect"):
                # cwic_fin_charge and cwic_fin_collect: what is owed is paid as far as the free cash goes.
                if kind == "charge":
                    self.owed += fp.raw(step[1])
                take = min(self.owed, twin.free())
                if self.owed > 0 and take > 0:
                    twin.money -= take
                    self.owed -= take
                out.append(["CWIC_VFFX", "owed", fp.show(self.owed, 5)])
            if kind not in QUIET:
                out += state(twin)
        return out


def expect(pack, money=0, held=0):
    """{part: lines} for the whole run, the parts in turn on one twin; '0' is the empty start, with the campaign's
    treasury (money, from the seat line) and no carry: the fixture sets the carry aside and puts it back after.
    held is the cash the economy held for the campaign's own trade bills (the seat line)."""
    course = Course(pack, money, held)
    wanted = {"0": state(course.twin)}
    for name, part in PARTS:
        wanted[name] = course.lines(part())
    return course, wanted


def settled_after(pack, before, year, k, unpaid):
    """The cells of the National Enterprise Board after the pulse settled year, from its cells before."""
    twin = vr.Fund(pack, 0 if unpaid else 10 ** 6 * ONE)
    for cell, text in zip(vr.Fund.CELLS, before):
        getattr(twin, cell)[1] = fp.raw(text)
    twin.settle(year, k)
    return [fp.show(getattr(twin, cell)[1], 5) for cell in vr.Fund.CELLS]


# --- Reading the log ----------------------------------------------------------------------------------------------

def read_log(path):
    parts, current = {"": []}, ""
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.search(r"(CWIC_VFFX;.*)$", line)
        if not match:
            continue
        fields = match[1].strip().split(";")
        if fields[:2] == ["CWIC_VFFX", "begin"]:
            current = fields[2]
            parts[current] = []
        elif fields[:2] == ["CWIC_VFFX", "end"]:
            current = ""
        else:
            parts[current].append(fields)
    return parts


class Report:
    def __init__(self):
        self.rows = []

    def add(self, name, passed, detail=""):
        self.rows.append((name, bool(passed), detail))

    def show(self):
        for name, passed, detail in self.rows:
            print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))
        failed = sum(1 for _, passed, _ in self.rows if not passed)
        print(f"{len(self.rows) - failed} of {len(self.rows)} checks passed.")
        return not failed


def same_line(logged, expected):
    """Words equal, numbers equal as counts: the game may print fewer trailing digits than the reference."""
    if len(logged) != len(expected) or logged[:2] != expected[:2]:
        return False
    try:
        return all(fp.raw(a) == fp.raw(b) for a, b in zip(logged[2:], expected[2:]))
    except ValueError:
        return logged == expected


def same_lines(logged, wanted):
    wrong = [(a, b) for a, b in zip(logged, wanted) if not same_line(a, b)]
    detail = f"{len(logged)} lines, {len(wanted)} wanted"
    if wrong:
        detail += f"; first difference: game {';'.join(wrong[0][0])} / reference {';'.join(wrong[0][1])}"
    return len(logged) == len(wanted) and not wrong, detail


def check(path):
    pack = vr.load()
    parts = read_log(path)
    report = Report()
    outside = parts.get("", [])
    seat = next((fields for fields in outside if fields[:2] == ["CWIC_VFFX", "seat"]), None)
    report.add("the fixture ran, with the market's scale read", seat is not None and fp.raw(seat[2]) > 0,
               f"scale {seat[2]}, vehicles' scale {seat[3]}, treasury {seat[4]}, year {seat[5]}" if seat else "no line")
    report.add("the fixture ran to its end", any(fields[:2] == ["CWIC_VFFX", "complete"] for fields in outside))
    held = fp.raw(seat[7]) if seat and len(seat) > 7 else 0
    report.add("the economy's sum of the cash held for trade bills was read", seat is not None and len(seat) > 7 and held >= 0,
               f"held for the campaign's own bills: {seat[7]}" if seat and len(seat) > 7 else "no figure")
    course, wanted = expect(pack, fp.raw(seat[4]) if seat else 0, held)
    passed, detail = same_lines(parts.get("0", []), wanted["0"])
    report.add("0: every vehicle starts empty", passed, detail)
    for name, _ in PARTS:
        passed, detail = same_lines(parts.get(name, []), wanted[name])
        report.add(TITLES[name], passed, detail)
    # What the reference course itself must show, so that a pass means the branches were taken.
    lines = [line for name, _ in PARTS for line in wanted[name]]
    picks = [line for line in wanted["P"] if line[1] == "pick"]
    report.add("P: the reference has every vehicle pick", {line[3] for line in picks} == {"1", "2", "3"}, f"{len(picks)} picks")
    outcomes = [";".join(line[1:]) for line in lines if line[1] in ("rescue", "fail")]
    report.add("R: the reference has a takeover paid, one unpaid and companies let fail",
               any(o.startswith("rescue;1") and o.endswith(";1") for o in outcomes)
               and any(o.startswith("rescue;1") and o.endswith(";0") for o in outcomes)
               and sum(1 for o in outcomes if o.startswith("fail;1")) >= 2, "; ".join(outcomes))
    unpaid = [line for line in wanted["A"] if line[1] == "cells" and line[2] == "1" and fp.raw(line[3 + vr.Fund.CELLS.index("unpaid")]) == ONE]
    report.add("A: the reference has a year the state body is not paid", bool(unpaid))
    # H. The branches of the held cash: nearly all held, a year unpaid with a full treasury, a charge owed, then paid.
    part = wanted["H"]
    frees = [line for line in part if line[1] == "free"]
    owed = [fp.raw(line[2]) for line in part if line[1] == "owed"]
    purses = [fp.raw(line[2]) for line in part if line[1] == "purse"]
    late = [fp.raw(line[3 + vr.Fund.CELLS.index("unpaid")]) for line in part if line[1] == "cells" and line[2] == "1"]
    report.add("H: the reference has the treasury held but for a short sum, then free again",
               len(frees) == 2 and frees[0][4:] == ["0", "1"] and frees[1][4:] == ["1", "1"] and fp.raw(frees[0][2]) > fp.raw(frees[1][2]),
               "; ".join(";".join(line[2:]) for line in frees))
    report.add("H: the reference has a year left unpaid with a treasury that could pay it, and paid once the cash is free",
               bool(late) and late[0] == ONE and late[-1] == 0 and bool(purses) and purses[0] > 1000 * ONE,
               f"treasury {fp.show(purses[0], 5) if purses else '-'}")
    # The treasury after the unpaid year, the charge, the collection and the paid year.
    charge = fp.raw(next(step[1] for step in part_h() if step[0] == "charge"))
    report.add("H: the reference has a charge owed in part and then collected in full, the held cash untouched",
               len(owed) == 2 and len(purses) == 4 and 0 < owed[0] < charge and owed[1] == 0
               and purses[0] - purses[1] == charge - owed[0] and purses[0] - purses[2] == charge,
               "owed " + "; ".join(fp.show(x, 5) for x in owed))

    # G. The branches of the two other kinds.
    part = wanted["G"]

    def cell(slot, name):
        return [fp.raw(line[3 + vr.Fund.CELLS.index(name)]) for line in part if line[1] == "cells" and line[2] == str(slot)]

    purses = [fp.raw(line[2]) for line in part if line[1] == "purse"]
    raised, paid, unpaid, cash = (cell(GUAR, name) for name in ("raised", "paid", "unpaid", "cash"))
    drawn = next((i for i, x in enumerate(raised) if x > 0), None)
    report.add("G: the reference has a guarantee draw private money with no charge on the treasury",
               drawn is not None and paid[drawn] == 0 and purses[drawn] == purses[drawn - 1],
               f"private money {fp.show(raised[-1], 5)}" if raised else "no line")
    report.add("G: the reference has a claim paid, one the treasury cannot pay, and nothing left in the vehicle once wound down",
               bool(paid) and paid[-1] > 0 and ONE in unpaid and cash[-1] == 0 and max(cash) > 0,
               f"claims paid {fp.show(paid[-1], 5)}" if paid else "no line")
    owing, sums = cell(OPTION, "unpaid"), cell(OPTION, "paid")
    first = next((i for i, x in enumerate(sums) if x > 0), None)
    report.add("G: the reference has a part of the commitment lost to an empty treasury, the next called at a larger sum, the later ones only as far as the fund lacks money",
               first is not None and ONE in owing[:first] and owing[first] == 0 and cell(OPTION, "level")[first] > ONE
               and all(a <= b for a, b in zip(sums[first:], sums[first + 1:])) and sums[first] < sums[-1] < 2 * sums[first],
               f"first part {fp.show(sums[first], 5)}, paid in all {fp.show(sums[-1], 5)}" if first is not None else "no line")
    states, shares, back = (cell(OPTION, name) for name in ("state", "share", "back"))
    bought = next((i for i, x in enumerate(states) if x == vr.BOUGHT * ONE), None)
    report.add("G: the reference has the managers buy the state's share at the settlement of the option's last year, and not before",
               bought is not None and states[bought - 1] == ONE and shares[bought] == 0 and shares[bought - 1] > 0
               and back[bought] > back[bought - 1] and purses[bought] > purses[bought - 1] and states[-1] == vr.BOUGHT * ONE,
               f"bought at line {bought}, the state has had {fp.show(back[-1], 5)}" if bought is not None else "never bought")
    late = [line for line in part if line[1] == "pick" and line[3] == str(OPTION + 1)]
    report.add("G: the reference has the bought fund pick again, and a gain after the purchase bring the state nothing",
               bool(late) and bought is not None and back[-1] == back[bought], f"{len(late)} picks")

    # T. Between the fixture's last line and the line of the day after, the game's own pulse has settled once.
    before = next((fields for fields in outside if fields[:2] == ["CWIC_VFFX", "before"]), None)
    after = next((fields for fields in outside if fields[:2] == ["CWIC_VFFX", "after"]), None)
    good = before is not None and after is not None
    if good:
        year = int(after[3])
        unpaid_after = fp.raw(after[5 + vr.Fund.CELLS.index("unpaid")]) == ONE
        settled = settled_after(pack, before[3:], year - 1, fp.raw(after[4]), unpaid_after)
        good = all(fp.raw(a) == fp.raw(b) for a, b in zip(after[5:], settled)) and len(after[5:]) == len(settled)
        detail = f"after {';'.join(after[5:])} / reference {';'.join(settled)}"
    else:
        detail = "no line of the day before or after"
    report.add("T: the day after, the game's own daily pulse settled the year before, as the reference does", good, detail)
    report.add("T: the pulse then holds the new year", after is not None and before is not None and after[2] == after[3] == before[2],
               ";".join(after[2:4]) if after else "no line")
    return report.show()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "check"])
    parser.add_argument("path", help="folder for the test mod, or the game.log to check")
    args = parser.parse_args()
    if args.action == "write":
        pack = vr.load()
        assert not vr.problems(pack)
        for name, text in render(pack).items():
            target = Path(args.path) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        print(f"Test mod written to {args.path}.")
    elif not check(args.path):
        sys.exit(1)


if __name__ == "__main__":
    raise SystemExit(main())
