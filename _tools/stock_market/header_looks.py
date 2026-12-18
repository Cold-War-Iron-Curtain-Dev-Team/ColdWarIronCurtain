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
    files.append((mod / GFX, "\n".join([*gfx, "}", ""]).encode("ascii")))
    return files
