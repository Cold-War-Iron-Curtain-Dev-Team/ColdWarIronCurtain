"""The decision-category headers of the venture capital ledgers in the stock screen's looks.

The user's ruling of 2026-12-17: the headers of The Covert Book, Technical Programmes and The Sponsor's
Ledger take the mainframe look (printer paper, the printer face) while the stock screen has it, and the
Workbench looks after it. They follow the screen's own look triggers, so the look gadget changes them too;
before the mainframe's date they keep their plain look.

A header is one window, and the game does not hide a window nested in a scripted window, so a look cannot be
a background of its own. Each look is a set of strips instead, one icon for the title, one for each line and
one for each gap, all the header's width, shown with its texts by the scripted GUI's _visible triggers. This
module draws the strips (written by build_baselines.py) and gives the builders in _tools/venture_capital the
elements of each look.
"""

from __future__ import annotations

from build_mainframe import LINE, PAPER_PENS, disc
from build_workbench import PAINTERS, Img

ART = "gfx/interface/stock_market/headers"
GFX = "interface/CWIC_Stock_Market_Header_Looks.gfx"
WIDTH = 520
TITLE_H = 32
STRIPS = (TITLE_H, LINE, 6, 8)          # the heights a header is made of: title, line, gap, foot

# (look, trigger, font of the lines, font of the title, left margin). The title is set in the look's own
# fixed-width face; the lines keep a proportional game face in the look's inks, because the
# ledgers' longest lines run to about 80 characters and a fixed-width face holds about 60 in a header.
LOOKS = (
    ("mf", "cwic_stock_look_mf = yes", "cwic_hdr_mf_16", "cwic_mf_16", 14),
    ("wb1", "cwic_stock_look_wb1 = yes", "cwic_hdr_wb1_16", "cwic_wb1_16_hdr", 14),
    ("wb2", "cwic_stock_look_wb2 = yes", "cwic_hdr_wb2_16", "cwic_wb2_16_hdr", 14),
)
# the colour of each look's line font: only greys, which read the same in either byte order
LINE_COLOURS = {"mf": 0xff222222, "wb1": 0xffffffff, "wb2": 0xff000000}
# the face of each look's lines: hoi_16mbs has a dark shadow in its glyphs, which smears dark ink, so the dark
# inks take garamond_14, the face the game itself prints in black (Main_14_black in interface/core.gfx)
LINE_FACES = {"mf": ("gfx/fonts/garamond_14",), "wb1": ("gfx/fonts/hoi_16mbs", "gfx/fonts/hoi_16mbs_cryllic"),
              "wb2": ("gfx/fonts/garamond_14",)}
PLAIN = "NOT = { cwic_stock_look_mf = yes } NOT = { cwic_stock_use_workbench = yes }"
HOLES = 12  # narrower than the screen paper's margin, so the lines keep the plain look's 492 px
assert set(PAPER_PENS) >= {"Y", "G", "R"}


def spans(line_ys, height):
    """(y, height, kind) strips that cover a header from 0 to height, given the y of every line below the
    title. kind is title, line_a or line_b (the paper's bands, three lines each), gap or foot."""
    out, at = [(0, TITLE_H, "title")], TITLE_H
    for n, y in enumerate(sorted(line_ys)):
        while y - at > 0:
            step = min(y - at, 6)
            if step != 6:
                raise ValueError(f"A header line at {y} leaves a gap of {y - at} pixels, not a multiple of 6.")
            out.append((at, 6, "gap"))
            at += 6
        if y != at:
            raise ValueError(f"Header lines overlap at {y}.")
        out.append((y, LINE, "line_a" if n // 3 % 2 == 0 else "line_b"))
        at = y + LINE
    if height - at != 8:
        raise ValueError(f"A header must end 8 pixels below its last line, not {height - at}.")
    out.append((at, 8, "foot"))
    return out


def sprite(look, kind):
    return f"GFX_cwic_hdr_{look}_{kind}"


def elements(look, line_ys, height):
    """Icon blocks (gui text) of one look's strips; the caller adds the texts after them."""
    out = []
    for n, (y, _, kind) in enumerate(spans(line_ys, height)):
        out += ["\t\ticonType = {", f'\t\t\tname = "hdr_{look}_{n}"', f"\t\t\tposition = {{ x = 0 y = {y} }}",
                f'\t\t\tspriteType = "{sprite(look, kind)}"', "\t\t\talwaystransparent = yes", "\t\t}"]
    return out


def visible_triggers(names_by_look):
    """The scripted GUI's _visible triggers: every element of a look shows only in that look."""
    rows = []
    for look, trigger, *_ in LOOKS:
        rows += [f"{name}_visible = {{ {trigger} }}" for name in names_by_look.get(look, [])]
    rows += [f"{name}_visible = {{ {PLAIN} }}" for name in names_by_look.get("plain", [])]
    return rows


# --------------------------------------------------------------------------------------------- the table
# A ledger row is a table row: a status icon, the holding's name, its status, and for a holding paid in
# stages one pip a stage (filled when paid). The icon and the pips are pictures with one frame per state,
# chosen by a variable through the scripted GUI's properties, so they need no copy per look.
LEFT = 14
ICON_STATES = ("none", "active", "building", "unpaid", "silenced", "ended")   # frame = index + 1
ICON = 14
COL_ICON = 0                     # x of each column from the left margin; the text columns as (x, width)
COL_NAME = (20, 204)
COL_STATUS = (228, 210)
COL_PIPS = 442
COL_STATUS_WIDE = (228, WIDTH - 2 * LEFT - 228)   # a row without pips: its status runs to the margin


def status_cell(stages):
    return COL_STATUS if stages else COL_STATUS_WIDE
PIP, PIP_STEP, MAX_STAGES = 8, 10, 5
METER_W, METER_H, METER_FRAMES = 84, 10, 21   # frame = exposure // 5 + 1, 0 to 100
TEXT_FIELDS = ("name", "key", "y", "title", "x", "w")


def text_box(name, key, x, y, w, font, height=18):
    # The box is wider than any line it carries: a text exactly as wide as its box wraps.
    return ["\t\tinstantTextBoxType = {", f'\t\t\tname = "{name}"', f"\t\t\tposition = {{ x = {x} y = {y} }}",
            f'\t\t\tfont = "{font}"', f'\t\t\ttext = "{key}"', f"\t\t\tmaxWidth = {w}",
            f"\t\t\tmaxHeight = {height}", "\t\t\tformat = left", "\t\t}"]


def header_boxes(boxes, height):
    """The header's texts in its plain look and in each of the stock screen's looks, and the names of the
    elements of each look. boxes: (name, key, y, title) or (name, key, y, title, x, w) in drawing order, x from
    the left margin and w the box's width (the whole line when left out)."""
    full = (0, WIDTH - 2 * LEFT)
    rows = [box if len(box) == 6 else (*box, *full) for box in boxes]
    out = []
    for name, key, y, title, x, w in rows:
        out += text_box(name, key, LEFT + x, y, w, "hoi_20b" if title else "hoi_16mbs", 24 if title else 18)
    names = {"plain": [row[0] for row in rows]}
    lines = sorted({y for _, _, y, title, _, _ in rows if not title})
    for look, _, font, title_font, left in LOOKS:
        out += elements(look, lines, height)
        names[look] = [f"hdr_{look}_{n}" for n in range(len(spans(lines, height)))]
        for name, key, y, title, x, w in rows:
            out += text_box(f"{name}_{look}", key, left + x, 4 if title else y, w, title_font if title else font,
                            24 if title else 18)
            names[look].append(f"{name}_{look}")
    return out, names


def icon_sprite(kind, stages=0):
    return {"icon": "GFX_cwic_hdr_icon", "meter": "GFX_cwic_hdr_meter"}.get(kind) or f"GFX_cwic_hdr_pips_{stages}"


def icon_boxes(icons):
    """Picture elements (name, sprite, x, y, variable), x from the left margin; drawn after every look's strips,
    so they go last in the window."""
    out = []
    for name, sprite_name, x, y, _ in icons:
        out += ["\t\ticonType = {", f'\t\t\tname = "{name}"', f"\t\t\tposition = {{ x = {LEFT + x} y = {y} }}",
                f'\t\t\tspriteType = "{sprite_name}"', "\t\t\talwaystransparent = yes", "\t\t}"]
    return out


def icon_properties(icons):
    """The scripted GUI's properties lines: each picture shows the frame its variable names."""
    return [f"{name} = {{ frame = {variable} }}" for name, _, _, _, variable in icons]


def row_icons(prefix, slot, y, variable_prefix, stages):
    """The status icon and, for a holding paid in stages, the pips of one row at y."""
    out = [(f"{prefix}_icon_{slot}", icon_sprite("icon"), COL_ICON, y + 2, f"{variable_prefix}icon_{slot}")]
    if stages:
        out.append((f"{prefix}_pips_{slot}", icon_sprite("pips", stages), COL_PIPS, y + 5, f"{variable_prefix}pips_{slot}"))
    return out


def icon_lines(prefix, slot, staged=0, struck=False):
    """Script lines that set a ledger row's status icon (ICON_STATES, frame = index + 1) from the ledger's
    arrays {prefix}_state, _built, _unpaid and _dark: none, active, building (paid in stages, not all paid),
    unpaid, silenced, ended; the later ones win."""
    icon = f"{prefix}_ui_icon_{slot}"
    held = [f"\t\tset_variable = {{ {icon} = 2 }}"]
    if staged:
        held.append(f"\t\tif = {{ limit = {{ check_variable = {{ {prefix}_built^{slot} < {staged} }} }} set_variable = {{ {icon} = 3 }} }}")
    held.append(f"\t\tif = {{ limit = {{ check_variable = {{ {prefix}_unpaid^{slot} = 1 }} }} set_variable = {{ {icon} = 4 }} }}")
    if struck:
        held.append(f"\t\tif = {{ limit = {{ check_variable = {{ {prefix}_dark^{slot} > 0 }} }} set_variable = {{ {icon} = 5 }} }}")
    return [f"\tset_variable = {{ {icon} = 1 }}",
            f"\tif = {{ limit = {{ check_variable = {{ {prefix}_state^{slot} = 1 }} }}", *held, "\t}",
            f"\telse_if = {{ limit = {{ check_variable = {{ {prefix}_state^{slot} = 2 }} }} set_variable = {{ {icon} = 6 }} }}"]


# --------------------------------------------------------------------------------------------- pictures
def paper_strip(kind, h):
    green = kind == "line_b"
    img = Img(WIDTH, h, (210, 230, 206) if green else (240, 242, 230))
    img.rect(0, 0, HOLES, h, (240, 242, 230))
    img.rect(WIDTH - HOLES, 0, HOLES, h, (240, 242, 230))
    for side in (HOLES - 1, WIDTH - HOLES):
        img.rect(side, 0, 1, h, (205, 205, 195))
    if kind.startswith("line"):
        for x in (2, WIDTH - 10):
            disc(img, x, (h - 8) // 2, 8, (58, 60, 62))
    if kind == "foot":
        img.rect(0, h - 1, WIDTH, 1, (150, 150, 140))
    return img


def workbench_strip(skin, kind, h):
    p = PAINTERS[skin]
    if skin == "wb1":
        img = Img(WIDTH, h, p.ground)
        img.rect(0, 0, 4, h, p.ink)
        img.rect(WIDTH - 4, 0, 4, h, p.ink)
        if kind == "title":
            img.rect(0, 0, WIDTH, 24, p.ink)
            for stripe in (6, 14):
                img.rect(WIDTH - 140, stripe, 136, 2, p.ground)
        if kind == "foot":
            img.rect(0, h - 4, WIDTH, 4, p.ink)
        return img
    img = Img(WIDTH, h, p.ground)
    img.rect(0, 0, 2, h, p.shine)
    img.rect(WIDTH - 2, 0, 2, h, p.ink)
    if kind == "title":
        img.rect(0, 0, WIDTH, 24, p.accent)
        img.bevel(0, 0, WIDTH, 24, p.shine, p.ink)
        img.rect(2, 22, WIDTH - 4, 2, p.ink)
    if kind == "foot":
        img.rect(0, h - 2, WIDTH, 2, p.ink)
    return img


KINDS = (("title", TITLE_H), ("line_a", LINE), ("line_b", LINE), ("gap", 6), ("foot", 8))
OUTLINE = (24, 24, 28)


def ring(img, x, y, d, colour):
    disc(img, x, y, d, OUTLINE)
    disc(img, x + 1, y + 1, d - 2, colour)


def icon_strip():
    """One 14 px frame per state in ICON_STATES. Each has a dark rim, so it reads on the dark plain header,
    the paper, the 1.x blue and the 2.x grey alike."""
    img = Img(ICON * len(ICON_STATES), ICON)
    for n, state in enumerate(ICON_STATES):
        x = n * ICON
        if state == "none":
            ring(img, x + 2, 2, 10, (150, 150, 150))
            disc(img, x + 4, 4, 6, (92, 92, 96))
        elif state == "active":
            ring(img, x, 0, ICON, (46, 170, 72))
            disc(img, x + 4, 3, 4, (170, 235, 180))
        elif state == "building":
            ring(img, x, 0, ICON, (238, 176, 40))
            img.rect(x + 7, 2, 1, 6, OUTLINE)
            img.rect(x + 7, 7, 4, 1, OUTLINE)
        elif state == "unpaid":
            ring(img, x, 0, ICON, (205, 40, 36))
            img.rect(x + 6, 3, 2, 5, (255, 255, 255))
            img.rect(x + 6, 9, 2, 2, (255, 255, 255))
        elif state == "silenced":
            ring(img, x, 0, ICON, (70, 78, 96))
            img.rect(x + 3, 6, 8, 2, (235, 235, 235))
        else:   # ended
            ring(img, x + 1, 1, 12, (128, 128, 128))
            for k in range(6):
                img.rect(x + 4 + k, 4 + k, 1, 1, OUTLINE)
                img.rect(x + 9 - k, 4 + k, 1, 1, OUTLINE)
    return img


def pips_strip(stages):
    """Frame k + 1 shows k of the stages paid: filled pips, then hollow ones."""
    w = (stages - 1) * PIP_STEP + PIP
    img = Img(w * (stages + 1), PIP)
    for k in range(stages + 1):
        for s in range(stages):
            ring(img, k * w + s * PIP_STEP, 0, PIP, (46, 170, 72) if s < k else (200, 200, 200))
    return img


def meter_strip():
    """Frame n + 1 fills n of the 20 steps of the exposure meter (5 points a step)."""
    img = Img(METER_W * METER_FRAMES, METER_H)
    inner = METER_W - 4
    for n in range(METER_FRAMES):
        x = n * METER_W
        img.rect(x, 0, METER_W, METER_H, OUTLINE)
        img.rect(x + 2, 2, inner, METER_H - 4, (205, 205, 205))
        fill = inner * n // (METER_FRAMES - 1)
        colour = (46, 170, 72) if n <= 7 else (238, 176, 40) if n <= 13 else (205, 40, 36)
        img.rect(x + 2, 2, fill, METER_H - 4, colour)
    return img


def table_art():
    """(file name, picture, frames, sprite) of the table's pictures."""
    out = [("icon.png", icon_strip(), len(ICON_STATES), icon_sprite("icon")),
           ("meter.png", meter_strip(), METER_FRAMES, icon_sprite("meter"))]
    out += [(f"pips_{n}.png", pips_strip(n), n + 1, icon_sprite("pips", n)) for n in range(1, MAX_STAGES + 1)]
    return out


def render_header_looks(mod):
    files, gfx = [], ["# The venture capital headers' fonts and strips in the stock screen's looks. Written by",
                      "# _tools/stock_market/header_looks.py through build_baselines.py.", "bitmapfonts = {"]
    for look, _, font, _, _ in LOOKS:
        pens = PAPER_PENS if look == "mf" else PAINTERS[look].pens
        gfx += ["\tbitmapfont = {", f'\t\tname = "{font}"', "\t\tfontfiles = {",
                *[f'\t\t\t"{face}"' for face in LINE_FACES[look]], "\t\t}", f"\t\tcolor = 0x{LINE_COLOURS[look]:08x}",
                "\t\ttextcolors = {", *[f"\t\t\t{k} = {{ {r} {g} {b} }}" for k, (r, g, b) in pens.items()],
                "\t\t}", "\t}"]
    gfx += ["}", "", "spriteTypes = {"]
    for look, *_ in LOOKS:
        for kind, h in KINDS:
            img = paper_strip(kind, h) if look == "mf" else workbench_strip(look, kind, h)
            path = f"{ART}/{look}_{kind}.png"
            files.append((mod / path, img.png()))
            gfx += ["\tspriteType = {", f'\t\tname = "{sprite(look, kind)}"', f'\t\ttextureFile = "{path}"', "\t}"]
    for file_name, img, frames, sprite_name in table_art():
        path = f"{ART}/{file_name}"
        files.append((mod / path, img.png()))
        gfx += ["\tspriteType = {", f'\t\tname = "{sprite_name}"', f'\t\ttextureFile = "{path}"',
                f"\t\tnoOfFrames = {frames}", "\t}"]
    files.append((mod / GFX, "\n".join([*gfx, "}", ""]).encode("ascii")))
    return files
