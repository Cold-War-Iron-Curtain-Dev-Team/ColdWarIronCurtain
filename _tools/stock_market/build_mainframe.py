"""Build the mainframe look of the stock screen: a console with a lamp readout over a printer's listing.

Writes, under Cold War Iron Curtain:
  interface/CWIC_Stock_Market_Mainframe.gui and .gfx
  common/scripted_guis/CWIC_Stock_Market_Mainframe.txt
  common/scripted_effects/CWIC_Stock_Market_Mainframe.txt
  gfx/interface/stock_market/mainframe/   the console, the paper, the lamps and the keys
  gfx/fonts/cwic_printer_16.fnt and .dds  the printer face (printer_font.py)
Nothing in them is edited by hand: change the layout or the drawing here and run build_baselines.py.

The look only shows: no view of the State and no Venture view (the user's ruling of 2026-12-17). It has the
selected asset's latest close in the console's display lamps, and the quotes, the weekly record or the
holdings on the paper. Every click is one of the screen's own effects, or one of the two in the effects file
written here, which step the selection through the listed assets.

What the machine is, and every fact about its console, comes from the research of 2026-12-17
(_local/stock-market-v3/research/eras/). CONSOLE below holds those facts; the rest is layout.
"""

from __future__ import annotations

from build_workbench import (
    ORIGIN,
    SCREEN,
    Img,
    block,
    button,
    element,
    grid,
    icon,
    text,
)
from build_workbench import sprite_name as wb_sprite_name
from printer_font import GLYPHS, render_printer_font

ART = "gfx/interface/stock_market/mainframe"
PRINTER = "gfx/fonts/cwic_printer_16"
SKIN = "mf"
CLEAR = (0, 0, 0, 0)

# ---------------------------------------------------------------------------------------------- console
# The IBM 650's console. Sources (research notes mainframe.csv, rows Q2-*): IBM, "650 Magnetic Drum
# Data-Processing Machine, Manual of Operation", Form 22-6060-1 (June 1955), pp. 47-53, Figures 40-48
# (http://www.bitsavers.org/pdf/ibm/650/): ten display digits with a sign block at their right; each digit
# two "binary" lamps (0 and 5) over five "quinary" lamps (0 to 4); the sign's upper lamp plus, its lower
# minus; four address digits; six operating lights. The colours are not in any text: the teal blocks with
# white lettering in a metal frame are read from one photograph of a restored machine (Mike Cowlishaw,
# File:IBM-650-panel.jpg, Wikimedia Commons, CC BY-SA 3.0), low confidence; the lamp colour is a guess.
CONSOLE = {
    "digits": 10,
    "bi": ("0", "5"),
    "quinary": ("0", "1", "2", "3", "4"),
    "sign": ("+", "-"),
    "address_digits": 4,
    "display_label": "DISPLAY",
    "address_label": "ADDRESS",
    "operating_label": "OPERATING",
    "metal": (168, 172, 170),           # the frame
    "metal_dark": (96, 100, 100),
    "block": (30, 82, 88),              # the lamp blocks
    "lamp_off": (54, 60, 56),
    "lamp_on": (255, 214, 120),
    "label": (238, 238, 238),
}

# --------------------------------------------------------------------------------------------- geometry
W, H = SCREEN
BAR_H = 22
LAMP = 10                       # a lamp's diameter
LAMP_PITCH = (22, 13)           # column and row pitch of the readout
BI_GAP = 5                      # between the bi pair and the quinary five
DISPLAY_AT = (58, 50)           # the first digit column's first lamp, in the screen
ADDRESS_GAP = 30
OPS_Y = (156, 172)              # the two rows of operating lamps
CAPTION_Y = 190
KEYS_Y = 212
KEY_H = 20
PAPER = (8, 240, 604, 382)      # the listing paper
HOLES = 22                      # the sprocket strip on each side of the paper
LINE = 18                       # a printed line
TEXT_X = PAPER[0] + HOLES + 10  # the left margin of the print
ROWS = 18                       # printed rows of the asset list (cwic_stock_screen_page in the screen's effects)

# The six operating lights under the 650's own labels, in its two rows of three (Manual of Operation, p. 50).
# What lights each in the game is the mod's choice; its tooltip says. PUNCH, the light of cards going out, is lit
# in a week in which the managers of the country's state fund dealt. (name, label, trigger, tooltip key)
OPERATING = (
    ("data", "DATA ADDRESS", "check_variable = { global.cwic_stock_quote^cwic_stock_screen_slot > 0 }",
     "CWIC_mf_lamp_data_tip"),
    ("program", "PROGRAM", "check_variable = { global.cwic_stock_weekday < 5 }", "CWIC_mf_lamp_program_tip"),
    ("punch", "PUNCH", ("has_variable = cwic_st_fund_dealt_week "
                        "check_variable = { cwic_st_fund_dealt_week = global.cwic_stock_week }"),
     "CWIC_mf_lamp_punch_tip"),
    ("instruction", "INSTRUCTION ADDRESS", "check_variable = { global.cwic_stock_weekday > 4 }",
     "CWIC_mf_lamp_instruction_tip"),
    ("accumulator", "ACCUMULATOR", "check_variable = { cwic_stock_lots^cwic_stock_screen_slot > 0 }",
     "CWIC_mf_lamp_accumulator_tip"),
    ("read", "READ", "has_country_flag = cwic_stock_screen_history", "CWIC_mf_lamp_read_tip"),
)

LIST_VIEW = ("NOT = { has_country_flag = cwic_stock_screen_history } "
             "NOT = { has_country_flag = cwic_stock_screen_portfolio }")
RECORD_VIEW = "has_country_flag = cwic_stock_screen_history"
HOLDINGS_VIEW = "has_country_flag = cwic_stock_screen_portfolio"      # its click clears the record's flag
KEEPS_FUND = "cwic_st_keeps_fund = yes"
SELECTED = "check_variable = { v = cwic_stock_screen_slot }"

# print columns: (x from the margin, width)
NAME, CLOSE, CHANGE, HELD = (0, 304), (304, 88), (400, 72), (480, 56)
P_NAME, P_LOTS, P_COST, P_VALUE, P_GAIN = (0, 276), (276, 40), (316, 76), (392, 76), (468, 80)
W_NAME, W_CLOSE, W_RETURN = (0, 280), (280, 112), (400, 144)


# ------------------------------------------------------------------------------------------------ drawing
def disc(img, x, y, d, colour):
    r = d / 2
    for yy in range(d):
        for xx in range(d):
            if (xx + 0.5 - r) ** 2 + (yy + 0.5 - r) ** 2 <= r * r:
                img.rect(x + xx, y + yy, 1, 1, colour)


def lamp(img, x, y, lit):
    disc(img, x - 1, y - 1, LAMP + 2, CONSOLE["metal_dark"])
    disc(img, x, y, LAMP, CONSOLE["lamp_on"] if lit else CONSOLE["lamp_off"])
    if lit:
        disc(img, x + 3, y + 2, 3, (255, 248, 220))


def label(img, x, y, words, colour):
    """Painted panel lettering in the printer face, one pixel a dot."""
    for n, char in enumerate(words):
        for r, row in enumerate(GLYPHS.get(char.upper(), GLYPHS["?"])):
            for c, dot in enumerate(row):
                if dot == "#":
                    img.rect(x + n * 7 + c, y + r, 1, 1, colour)


def column_rows():
    """The y of each lamp of a digit column, bi lamps first."""
    bi = [k * LAMP_PITCH[1] for k in range(len(CONSOLE["bi"]))]
    top = bi[-1] + LAMP_PITCH[1] + BI_GAP
    return bi + [top + k * LAMP_PITCH[1] for k in range(len(CONSOLE["quinary"]))]


def digit_lamps(digit):
    """Which lamps of a column are lit for a digit: one bi lamp and one quinary lamp."""
    bi = 1 if digit >= 5 else 0
    return {bi, len(CONSOLE["bi"]) + digit % 5}


def column_strip(frames, lit_for):
    """A sprite strip: one frame per state of a lamp column."""
    rows = column_rows() if frames == 10 else [k * LAMP_PITCH[1] for k in range(len(CONSOLE["sign"]))]
    fw, fh = LAMP + 4, rows[-1] + LAMP + 4
    img = Img(fw * frames, fh, CLEAR)
    for f in range(frames):
        on = lit_for(f)
        for k, y in enumerate(rows):
            lamp(img, f * fw + 2, y + 2, k in on)
    return img, (fw, fh)


def display_x(col):
    return DISPLAY_AT[0] + col * LAMP_PITCH[0]


def address_x(col):
    return display_x(CONSOLE["digits"] + 1) + ADDRESS_GAP + col * LAMP_PITCH[0]


def backdrop():
    img = Img(W, H, CONSOLE["metal"])
    dark, lit = CONSOLE["metal_dark"], CONSOLE["label"]
    img.rect(0, 0, W, BAR_H, dark)
    img.rect(0, PAPER[1] - 6, W, H - PAPER[1] + 6, (58, 60, 62))       # the printer's well
    img.outline(0, 0, W, H, (30, 30, 30))
    rows = column_rows()
    x0, y0 = DISPLAY_AT
    # the panel's legends above the blocks; the lamp labels are drawn on the blocks below
    label(img, x0, y0 - 22, CONSOLE["display_label"], lit)
    label(img, address_x(0), y0 - 22, CONSOLE["address_label"], lit)
    img.rect(x0 - 4, y0 - 6, display_x(CONSOLE["digits"] + 1) - x0 + 4, 1, lit)
    img.rect(address_x(0) - 4, y0 - 6, CONSOLE["address_digits"] * LAMP_PITCH[0] + 4, 1, lit)
    block = CONSOLE["block"]
    img.rect(x0 - 20, y0 - 4, display_x(CONSOLE["digits"]) - x0 + 52, rows[-1] + LAMP + 12, block)
    img.rect(address_x(0) - 6, y0 - 4, CONSOLE["address_digits"] * LAMP_PITCH[0] + 8, rows[-1] + LAMP + 12, block)
    for k, word in enumerate([*CONSOLE["bi"], *CONSOLE["quinary"]]):
        label(img, x0 - 16, y0 + rows[k] + 2, word, lit)
    # every lamp unlit: the lit ones are drawn over it by the strips
    for col in range(CONSOLE["digits"]):
        for y in rows:
            lamp(img, display_x(col) + 2, y0 + y + 2, False)
    for k in range(len(CONSOLE["sign"])):
        lamp(img, display_x(CONSOLE["digits"]) + 2, y0 + k * LAMP_PITCH[1] + 2, False)
        label(img, display_x(CONSOLE["digits"]) + 16, y0 + k * LAMP_PITCH[1] + 2, CONSOLE["sign"][k], lit)
    for col in range(CONSOLE["address_digits"]):
        for y in rows:
            lamp(img, address_x(col) + 2, y0 + y + 2, False)
    block = CONSOLE["block"]
    img.rect(x0 - 20, OPS_Y[0] - 4, 3 * OP_PITCH + 8, OPS_Y[1] - OPS_Y[0] + LAMP + 8, block)
    for n, (_, words, _, _) in enumerate(OPERATING):
        x, y = op_at(n)
        lamp(img, x, y, False)
        label(img, x + LAMP + 6, y - 2, words, lit)
    return img


OP_PITCH = 172


def op_at(n):
    return DISPLAY_AT[0] - 14 + n % 3 * OP_PITCH, OPS_Y[n // 3]


def paper(w, h):
    """Continuous stationery: sprocket holes down both sides, a green band every three lines."""
    img = Img(w, h, (240, 242, 230))
    for top in range(6, h, 6 * LINE):
        img.rect(HOLES, top, w - 2 * HOLES, 3 * LINE, (210, 230, 206))
    for side in (0, w - HOLES):
        img.rect(side + HOLES // 2 if side == 0 else side, 0, 1, h, (205, 205, 195))
        for y in range(9, h, LINE):
            disc(img, side + 7, y - 4, 8, (58, 60, 62))
    return img


def key(w, h, down=False):
    """A console key: a raised rectangle, lit from within while its view or state holds."""
    face = (236, 226, 196) if down else (78, 82, 84)
    img = Img(w, h, face)
    img.bevel(0, 0, w, h, (200, 204, 204) if not down else (255, 248, 220), (30, 30, 30))
    return img


def tick(w, h):
    """A blue pencil tick in the paper's margin beside the selected line."""
    img = Img(w, h, CLEAR)
    pencil = (40, 70, 160)
    for k in range(4):
        img.rect(2 + k, 8 + k, 2, 2, pencil)
    for k in range(7):
        img.rect(6 + k, 11 - k, 2, 2, pencil)
    return img


# ------------------------------------------------------------------------------------------------- layout
def key_button(name, x, w, key_text, click, when=None, tip=None, visible=None, shift=None, enabled=None):
    """A console key, and its lit twin while `when` holds."""
    els = [button(name, x, KEYS_Y, w, KEY_H, key_text, click=click, shift=shift, enabled=enabled, tip=tip, sprite="key",
                  # NOT = { AND = { ... } }: the game reads NOT with several conditions as "none of them"
                  visible=f"NOT = {{ AND = {{ {when} }} }} {visible or ''}".strip() if when else visible,
                  font="panel")]
    if when:
        els.append(button(name + "_on", x, KEYS_Y, w, KEY_H, key_text, click=click, shift=shift, enabled=enabled,
                          tip=tip, sprite="keylit", visible=f"{when} {visible or ''}".strip(), font="ink"))
    return els


def print_line(name, x, y, w, key_text, fmt="left", tip=None):
    return text(name, x, y, w, key_text, fmt=fmt, tip=tip, font="")


def root_window():
    els = [
        text("mf_title", 8, 3, 460, "CWIC_mf_title", font="panel"),
        button("mf_back", W - 110, 1, 28, 20, "CWIC_mf_back", click="cwic_stock_click_back",
               tip="CWIC_stock_screen_back_tip", sprite="key", font="panel"),
        button("mf_toggle", W - 78, 1, 48, 20, "CWIC_mf_look", click="cwic_stock_click_toggle_ui",
               tip="CWIC_wb_toggle_tip", sprite="key", font="panel"),
        button("mf_close", W - 26, 1, 24, 20, "CWIC_mf_close", click="cwic_stock_click_close", tip="CLOSE",
               sprite="key", font="panel", shortcut="ESCAPE"),
    ]
    x0, y0 = DISPLAY_AT
    for col in range(CONSOLE["digits"]):
        place = CONSOLE["digits"] - 1 - col
        els.append(icon(f"mf_digit_{place}", display_x(col), y0, "digits", prop=f"frame = cwic_stock_mf_d{place}"))
    els.append(icon("mf_sign", display_x(CONSOLE["digits"]), y0, "sign", prop="frame = cwic_stock_mf_sign"))
    for col in range(CONSOLE["address_digits"]):
        place = CONSOLE["address_digits"] - 1 - col
        els.append(icon(f"mf_addr_{place}", address_x(col), y0, "digits", prop=f"frame = cwic_stock_mf_a{place}"))
    # one transparent text over the display and address lamps carries the plain figure as a tooltip
    els.append(text("mf_display_tip", x0 - 4, y0, address_x(CONSOLE["address_digits"]) - (x0 - 4), "CWIC_mf_blank",
                    h=96, tip="CWIC_mf_display_tip"))
    for n, (name, words, lit, tip) in enumerate(OPERATING):
        x, y = op_at(n)
        els += [icon(f"mf_op_{name}", x - 1, y - 1, "lamplit", LAMP, LAMP, visible=lit),
                text(f"mf_op_{name}_tip", x - 2, y - 3, LAMP + 10 + 7 * len(words), "CWIC_mf_blank", h=16, tip=tip)]
    els.append(text("mf_caption", 20, CAPTION_Y, 584, "CWIC_mf_caption", font="panel"))
    x = x0 - 16
    for name, w, words, click in (("prev", 40, "CWIC_mf_prev", "cwic_stock_mf_click_prev"),
                                  ("next", 40, "CWIC_mf_next", "cwic_stock_mf_click_next")):
        els += key_button("mf_" + name, x, w, words, click, tip=f"CWIC_mf_{name}_tip")
        x += w + 6
    x += 14
    for name, w, words, click, when in (
            ("list", 64, "CWIC_mf_key_list", "cwic_stock_click_trading", LIST_VIEW),
            ("record", 72, "CWIC_mf_key_record", "cwic_stock_click_history", RECORD_VIEW),
            ("holdings", 88, "CWIC_mf_key_holdings", "cwic_stock_click_portfolio", HOLDINGS_VIEW)):
        els += key_button("mf_" + name, x, w, words, click, when=when, tip=f"CWIC_mf_key_{name}_tip")
        x += w + 6
    x += 14
    # the paper feed: a page of the list up or down; the record's weeks
    els += key_button("mf_feed_up", x, 32, "CWIC_mf_feed_up", "cwic_stock_click_rows_up",
                      shift="cwic_stock_click_rows_page_up", tip="CWIC_stock_rows_up_tip", visible=LIST_VIEW)
    els += key_button("mf_feed_down", x + 38, 32, "CWIC_mf_feed_down", "cwic_stock_click_rows_down",
                      shift="cwic_stock_click_rows_page_down", tip="CWIC_stock_rows_down_tip", visible=LIST_VIEW)
    for name, dx, w, words, click, enabled in (
            ("earlier", 0, 32, "CWIC_mf_week_earlier", "cwic_stock_click_earlier",
             "check_variable = { cwic_stock_screen_week > 0 }"),
            ("later", 38, 32, "CWIC_mf_week_later", "cwic_stock_click_later",
             "cwic_stock_screen_has_later_week = yes"),
            ("latest", 76, 32, "CWIC_mf_week_latest", "cwic_stock_click_latest", None)):
        els += key_button("mf_" + name, x + dx, w, words, click, tip=f"CWIC_mf_{name}_tip", visible=RECORD_VIEW,
                          enabled=enabled)
    els.append(icon("mf_paper", PAPER[0], PAPER[1], "paper", PAPER[2], PAPER[3]))
    return {"suffix": "", "elements": els, "entries": [], "root": True}


def paper_at(dy):
    """A y on the paper: the print starts a line below the top edge."""
    return PAPER[1] + 6 + dy


def list_view():
    m = TEXT_X
    els = [print_line("mf_hdr_" + n, m + col[0], paper_at(0), col[1], key_text, fmt=fmt) for n, col, key_text, fmt in (
        ("close", CLOSE, "CWIC_wb_col_quote", "right"),
        ("change", CHANGE, "CWIC_wb_col_change", "right"), ("held", HELD, "CWIC_wb_col_held", "right"))]
    els += [button("mf_filter", m, paper_at(0), 110, LINE, "CWIC_ipo_filter", click="cwic_stock_click_filter",
                   tip="CWIC_ipo_filter_tip", sprite="blank", font="ink"),
            button("mf_recent", m + 116, paper_at(0), 174, LINE, "CWIC_ipo_recent", click="cwic_stock_click_recent",
                   tip="CWIC_ipo_notice_tip", sprite="blank", font="ink")]
    els.append(grid("mf_rows", m, paper_at(2 * LINE), 560, ROWS * LINE, (560, LINE), "cwic_stock_screen_rows",
                    "_mf_row"))
    row = {"suffix": "_mf_row", "w": 560, "h": LINE, "elements": [
        button("mf_select", -18, 0, 578, LINE, click="cwic_stock_click_select", tip="CWIC_stock_screen_select_tt",
               sprite="blank"),
        icon("mf_tick", -22, -2, "tick", 18, LINE, visible=SELECTED),
        print_line("mf_row_name", NAME[0], 0, NAME[1], "CWIC_wb_row_name"),
        print_line("mf_row_close", CLOSE[0], 0, CLOSE[1], "CWIC_wb_row_quote", fmt="right"),
        print_line("mf_row_change", CHANGE[0], 0, CHANGE[1], "CWIC_wb_row_change", fmt="right"),
        print_line("mf_row_held", HELD[0], 0, HELD[1], "CWIC_wb_row_lots", fmt="right"),
    ]}
    return {"suffix": "_list", "visible": LIST_VIEW, "elements": els, "entries": [row]}


def record_view():
    m = TEXT_X
    some = "check_variable = { global.cwic_stock_history_count > 0 }"
    els = [
        print_line("mf_week_date", m, paper_at(0), 540, "CWIC_stock_screen_week_date"),
        print_line("mf_week_empty", m, paper_at(0), 540, "CWIC_stock_screen_empty_history"),
        print_line("mf_week_hdr_asset", m + W_NAME[0], paper_at(2 * LINE), W_NAME[1], "CWIC_wb_col_asset"),
        print_line("mf_week_hdr_close", m + W_CLOSE[0], paper_at(2 * LINE), W_CLOSE[1], "CWIC_stock_screen_close_header",
                   fmt="right"),
        print_line("mf_week_hdr_return", m + W_RETURN[0], paper_at(2 * LINE), W_RETURN[1],
                   "CWIC_stock_screen_return_header", fmt="right"),
        {"kind": "window", "name": "mf_week_scroll", "x": m, "y": paper_at(4 * LINE), "w": 580,
         "h": 16 * LINE, "scroll": True,
         "elements": [grid("mf_week_rows", 0, 0, 560, "100%%", (560, LINE), "cwic_stock_screen_closes", "_mf_week_row")]},
    ]
    els[0]["visible"] = some
    els[1]["visible"] = "check_variable = { global.cwic_stock_history_count = 0 }"
    row = {"suffix": "_mf_week_row", "w": 560, "h": LINE, "elements": [
        print_line("mf_week_asset", W_NAME[0], 0, W_NAME[1], "CWIC_stock_screen_week_name"),
        print_line("mf_week_close", W_CLOSE[0], 0, W_CLOSE[1], "CWIC_stock_screen_week_close", fmt="right"),
        print_line("mf_week_return", W_RETURN[0], 0, W_RETURN[1], "CWIC_stock_screen_week_return", fmt="right"),
    ]}
    return {"suffix": "_record", "visible": RECORD_VIEW, "elements": els, "entries": [row]}


def holdings_view():
    """What the country's state fund holds, or one text where the country keeps none."""
    m = TEXT_X
    els = [
        *[print_line(f"mf_fund_line_{n + 1}", m, paper_at(n * LINE), 560, f"CWIC_st_fund_line_{n + 1}") for n in range(3)],
        text("mf_summary", m, paper_at(4 * LINE), 560, "CWIC_stock_summary", h=4 * LINE, font=""),
        *[print_line("mf_pos_hdr_" + n, m + col[0], paper_at(9 * LINE), col[1], key_text, fmt=fmt)
          for n, col, key_text, fmt in (("name", P_NAME, "CWIC_wb_col_holdings", "left"),
                                        ("lots", P_LOTS, "CWIC_wb_col_lots", "right"),
                                        ("cost", P_COST, "CWIC_wb_col_cost", "right"),
                                        ("value", P_VALUE, "CWIC_wb_col_value", "right"),
                                        ("gain", P_GAIN, "CWIC_wb_col_gain", "right"))],
    ]
    for el in els:
        el["visible"] = KEEPS_FUND
    # A country without a fund holds nothing, so the list of holdings prints nothing for it.
    els += [grid("mf_positions", m, paper_at(11 * LINE), 560, 9 * LINE, (560, LINE), "cwic_stock_positions", "_mf_pos_row"),
            text("mf_fund_none", m, paper_at(0), 560, "CWIC_st_fund_none", h=6 * LINE, font="", visible=f"NOT = {{ {KEEPS_FUND} }}")]
    row = {"suffix": "_mf_pos_row", "w": 560, "h": LINE, "elements": [
        button("mf_pos_select", -18, 0, 578, LINE, click="cwic_stock_click_select", tip="CWIC_stock_screen_select_tt",
               sprite="blank"),
        icon("mf_pos_tick", -22, -2, "tick", 18, LINE, visible=SELECTED),
        print_line("mf_pos_name", P_NAME[0], 0, P_NAME[1], "CWIC_wb_row_name"),
        print_line("mf_pos_lots", P_LOTS[0], 0, P_LOTS[1], "CWIC_wb_row_lots", fmt="right"),
        print_line("mf_pos_cost", P_COST[0], 0, P_COST[1], "CWIC_wb_pos_cost", fmt="right"),
        print_line("mf_pos_value", P_VALUE[0], 0, P_VALUE[1], "CWIC_wb_pos_value", fmt="right"),
        print_line("mf_pos_gain", P_GAIN[0], 0, P_GAIN[1], "CWIC_wb_pos_gain", fmt="right"),
    ]}
    return {"suffix": "_holdings", "visible": HOLDINGS_VIEW, "elements": els, "entries": [row]}


def windows():
    return [root_window(), list_view(), record_view(), holdings_view()]


# ------------------------------------------------------------------------------------------------ files
INK, PENCIL, RED = (34, 34, 34), (40, 70, 160), (150, 26, 26)
# The plain print is black; a heading or a loss prints in the ribbon's red half; the selected line's figures
# are in the analyst's blue pencil (L). A font's own colour is grey, which reads the same in either byte order.
PAPER_PENS = {"W": INK, "L": PENCIL, "B": INK, "H": RED, "Y": INK, "G": INK, "R": RED, "C": INK, "M": RED,
              "T": INK, "g": (110, 110, 110)}
PANEL_PENS = {"W": CONSOLE["label"], "L": CONSOLE["label"], "B": CONSOLE["label"], "H": CONSOLE["lamp_on"],
              "Y": CONSOLE["lamp_on"], "G": CONSOLE["label"], "R": (255, 150, 120), "C": CONSOLE["label"],
              "M": (255, 150, 120), "T": CONSOLE["label"], "g": (190, 190, 190)}
FONTS = (("cwic_mf_16", 0xff222222, PAPER_PENS), ("cwic_mf_16_panel", 0xffeeeeee, PANEL_PENS),
         ("cwic_mf_16_ink", 0xff222222, PAPER_PENS))


def walk(elements):
    for el in elements:
        yield el
        if el["kind"] == "window":
            yield from walk(el["elements"])


def sprite_size(el):
    kind = el["sprite"]
    if kind == "digits":
        return DIGIT_FRAME
    if kind == "sign":
        return SIGN_FRAME
    return el["w"], el["h"]


def sprite_name(el):
    kind = el["sprite"]
    if kind in ("digits", "sign"):
        return f"GFX_cwic_mf_{kind}"
    return f"GFX_cwic_mf_{kind}_{el['w']}x{el['h']}"


DIGIT_STRIP, DIGIT_FRAME = column_strip(10, digit_lamps)
SIGN_STRIP, SIGN_FRAME = column_strip(2, lambda f: {f})


def needed_sprites():
    found = {}
    for window in windows():
        for part in (window, *window["entries"]):
            for el in walk(part["elements"]):
                if el["kind"] in ("button", "icon"):
                    found[sprite_name(el)] = (el["sprite"], *sprite_size(el))
    return found


def draw(kind, w, h):
    if kind == "key":
        return key(w, h)
    if kind == "keylit":
        return key(w, h, down=True)
    if kind == "paper":
        return paper(w, h)
    if kind == "tick":
        return tick(w, h)
    if kind == "blank":
        return Img(w, h, CLEAR)
    if kind == "lamplit":
        img = Img(w + 2, h + 2, CLEAR)
        lamp(img, 1, 1, True)
        return img
    if kind == "digits":
        return DIGIT_STRIP
    if kind == "sign":
        return SIGN_STRIP
    raise ValueError(kind)


def render_art():
    pictures = {"GFX_cwic_mf_backdrop": backdrop()}
    for name, (kind, w, h) in needed_sprites().items():
        pictures[name] = draw(kind, w, h)
    return [(f"{ART}/{name[len('GFX_cwic_mf_'):]}.png", img.png()) for name, img in sorted(pictures.items())]


def render_gfx():
    out = ["# The mainframe stock screen's fonts and sprites. Written by _tools/stock_market/build_mainframe.py.",
           "bitmapfonts = {"]
    for name, colour, pens in FONTS:
        out += ["\tbitmapfont = {", f'\t\tname = "{name}"', f'\t\tpath = "{PRINTER}"', f"\t\tcolor = 0x{colour:08x}",
                "\t\ttextcolors = {", *[f"\t\t\t{k} = {{ {r} {g} {b} }}" for k, (r, g, b) in pens.items()], "\t\t}",
                "\t}"]
    out += ["}", "", "spriteTypes = {", "\tspriteType = {", '\t\tname = "GFX_cwic_mf_backdrop"',
            f'\t\ttextureFile = "{ART}/backdrop.png"', "\t}"]
    for name, (kind, _, _) in needed_sprites().items():
        out += ["\tspriteType = {", f'\t\tname = "{name}"', f'\t\ttextureFile = "{ART}/{name[len("GFX_cwic_mf_"):]}.png"']
        if kind == "digits":
            out.append("\t\tnoOfFrames = 10")
        if kind == "sign":
            out.append("\t\tnoOfFrames = 2")
        if kind in ("key", "keylit", "blank"):
            out.append('\t\teffectFile = "gfx/FX/buttonstate.lua"')
        out.append("\t}")
    return "\n".join([*out, "}", ""])


def mf_element(el, depth):
    """build_workbench's element() (fonts cwic_mf_16, cwic_mf_16_panel, cwic_mf_16_ink) with this look's
    sprite names in place of the ones it would give."""
    lines = [line.replace("cwic_mf_vertical_slider", "right_vertical_slider") for line in element(SKIN, el, depth)]
    if el["kind"] in ("button", "icon"):
        lines = [line.replace(f'"{wb_sprite_name(SKIN, el)}"', f'"{sprite_name(el)}"') for line in lines]
    return lines


def render_gui():
    out = ["# The mainframe stock screen: a console over a printer's listing. Written by",
           "# _tools/stock_market/build_mainframe.py. It only shows: no view of the State, no Venture view.", "guiTypes = {"]
    for window in windows():
        name = f"cwic_stock_mf{window['suffix']}"
        left, top = ORIGIN if window.get("root") else (0, 0)
        head = [f'name = "{name}"', f"position = {{ x = {left} y = {top} }}", f"size = {{ width = {W} height = {H} }}"]
        if window.get("root"):
            head += block("background", ['name = "Background"', 'quadTextureSprite = "GFX_cwic_mf_backdrop"'], 0)
        for el in window["elements"]:
            head += mf_element(el, 0)
        out += block("containerWindowType", head, 1)
        for entry in window["entries"]:
            lines = [f'name = "cwic_stock_mf{entry["suffix"]}"', "position = { x = 0 y = 0 }",
                     f"size = {{ width = {entry['w']} height = {entry['h']} }}"]
            for el in entry["elements"]:
                lines += mf_element(el, 0)
            out += block("containerWindowType", lines, 1)
    return "\n".join([*out, "}", ""])


def render_scripted_gui():
    out = ["# The mainframe stock screen. Written by _tools/stock_market/build_mainframe.py.",
           "# Read after CWIC_Stock_Market_Screen.txt; the console's window comes before its views.", "scripted_gui = {"]
    for window in windows():
        name = f"cwic_stock_mf{window['suffix']}"
        lines = ["ai_enabled = { always = no }", "context_type = player_context"]
        if window.get("root"):
            lines += [f'window_name = "{name}"',
                      ("visible = { check_variable = { show_finance = 1 } has_country_flag = cwic_stock_screen_open "
                       "cwic_stock_enabled = yes cwic_stock_look_mf = yes }")]
        else:
            lines += ['parent_scripted_gui = "cwic_stock_mf"', f'window_name = "{name}"',
                      f"visible = {{ {window['visible']} }}"]
        lists, properties, triggers, effects = [], [], [], []
        for part in (window, *window["entries"]):
            for el in walk(part["elements"]):
                if el["kind"] == "grid":
                    lists.append(f"{el['name']} = {{ array = {el['array']} change_scope = no "
                                 f"entry_container = cwic_stock_mf{el['entry']} }}")
                if el.get("prop"):
                    properties.append(f"{el['name']} = {{ {el['prop']} }}")
                if el.get("visible"):
                    triggers.append(f"{el['name']}_visible = {{ {el['visible']} }}")
                if el.get("enabled"):
                    triggers.append(f"{el['name']}_click_enabled = {{ {el['enabled']} }}")
                if el.get("click"):
                    effects.append(f"{el['name']}_click = {{ {el['click']} = yes }}")
                if el.get("shift"):
                    effects.append(f"{el['name']}_shift_click = {{ {el['shift']} = yes }}")
        for title, rows in (("dynamic_lists", lists), ("properties", properties), ("triggers", triggers)):
            if rows:
                lines += block(title, rows, 0)
        lines += block("effects", effects, 0)
        out += block(name, lines, 1)
    return "\n".join([*out, "}", ""])


def render_effects():
    """The readout and the two selection keys. Ten digits by whole-number steps: the close times 1000 is a
    whole number far below the game's overflow, and modulo_temp_variable is exact on whole numbers."""
    digits, address = CONSOLE["digits"], CONSOLE["address_digits"]
    out = ["# Written by _tools/stock_market/build_mainframe.py.",
           "# The console's readout: the selected asset's close as a word of ten digits in the display lamps,",
           "# its slot in the address lamps. A lamp column's frame is its digit plus one; the sign's frame is 1",
           "# for plus, 2 for minus.",
           "cwic_stock_mf_readout = {",
           "\tset_temp_variable = { cwic_stock_mf_word = global.cwic_stock_quote^cwic_stock_screen_slot }",
           "\tset_variable = { cwic_stock_mf_sign = 1 }",
           "\tif = {",
           "\t\tlimit = { check_variable = { cwic_stock_mf_word < 0 } }",
           "\t\tset_variable = { cwic_stock_mf_sign = 2 }",
           "\t\tmultiply_temp_variable = { cwic_stock_mf_word = -1 }",
           "\t}",
           # capped before the product: a product must stay under about 922 million (fixedpoint.py), and no
           # close comes near 900,000 points
           "\tif = {",
           "\t\tlimit = { check_variable = { cwic_stock_mf_word > 899999.999 } }",
           "\t\tset_temp_variable = { cwic_stock_mf_word = 899999.999 }",
           "\t}",
           "\tmultiply_temp_variable = { cwic_stock_mf_word = 1000 }",
           "\tround_temp_variable = cwic_stock_mf_word"]
    for k in range(digits):
        out += [f"\tset_variable = {{ cwic_stock_mf_d{k} = cwic_stock_mf_word }}",
                f"\tmodulo_variable = {{ cwic_stock_mf_d{k} = 10 }}",
                f"\tsubtract_from_temp_variable = {{ cwic_stock_mf_word = cwic_stock_mf_d{k} }}",
                "\tdivide_temp_variable = { cwic_stock_mf_word = 10 }",
                f"\tadd_to_variable = {{ cwic_stock_mf_d{k} = 1 }}"]
    out += ["\tset_temp_variable = { cwic_stock_mf_word = cwic_stock_screen_slot }"]
    for k in range(address):
        out += [f"\tset_variable = {{ cwic_stock_mf_a{k} = cwic_stock_mf_word }}",
                f"\tmodulo_variable = {{ cwic_stock_mf_a{k} = 10 }}",
                f"\tsubtract_from_temp_variable = {{ cwic_stock_mf_word = cwic_stock_mf_a{k} }}",
                "\tdivide_temp_variable = { cwic_stock_mf_word = 10 }",
                f"\tadd_to_variable = {{ cwic_stock_mf_a{k} = 1 }}"]
    out += ["}", "",
            "# The address keys: the asset before or after the selected one among the listed assets.",
            "cwic_stock_mf_click_prev = {", "\tset_temp_variable = { cwic_stock_mf_step = -1 }",
            "\tcwic_stock_mf_step_selection = yes", "}", "",
            "cwic_stock_mf_click_next = {", "\tset_temp_variable = { cwic_stock_mf_step = 1 }",
            "\tcwic_stock_mf_step_selection = yes", "}", "",
            "cwic_stock_mf_step_selection = {",
            "\tset_temp_variable = { cwic_stock_mf_at = -1 }",
            "\tfor_each_loop = {",
            "\t\tarray = cwic_stock_filtered",
            "\t\tindex = i",
            "\t\tvalue = v",
            "\t\tif = {",
            "\t\t\tlimit = { check_variable = { v = cwic_stock_screen_slot } }",
            "\t\t\tset_temp_variable = { cwic_stock_mf_at = i }",
            "\t\t}",
            "\t}",
            "\tadd_to_temp_variable = { cwic_stock_mf_at = cwic_stock_mf_step }",
            "\tset_temp_variable = { cwic_stock_mf_last = cwic_stock_filtered^num }",
            "\tsubtract_from_temp_variable = { cwic_stock_mf_last = 1 }",
            "\tif = {",
            "\t\tlimit = { check_variable = { cwic_stock_mf_at < 0 } }",
            "\t\tset_temp_variable = { cwic_stock_mf_at = 0 }",
            "\t}",
            "\tif = {",
            "\t\tlimit = { check_variable = { cwic_stock_mf_at > cwic_stock_mf_last } }",
            "\t\tset_temp_variable = { cwic_stock_mf_at = cwic_stock_mf_last }",
            "\t}",
            "\tif = {",
            "\t\tlimit = { check_variable = { cwic_stock_mf_last > -1 } }",
            "\t\tset_variable = { cwic_stock_screen_slot = cwic_stock_filtered^cwic_stock_mf_at }",
            "\t}",
            "\tcwic_stock_screen_refresh = yes",
            "\tcwic_stock_screen_build_chart = yes",
            "}", ""]
    return "\n".join(out)


def render_mainframe(mod):
    """(path, bytes) for every file of the look. Text is given with LF line ends, as the compiler expects."""
    text_files = [("interface/CWIC_Stock_Market_Mainframe.gui", render_gui()),
                  ("interface/CWIC_Stock_Market_Mainframe.gfx", render_gfx()),
                  ("common/scripted_guis/CWIC_Stock_Market_Mainframe.txt", render_scripted_gui()),
                  ("common/scripted_effects/CWIC_Stock_Market_Mainframe.txt", render_effects())]
    files = [(path, content.encode("ascii")) for path, content in text_files]
    files += render_printer_font(PRINTER, "CWIC printer") + render_art()
    return [(mod / path, content) for path, content in files]
