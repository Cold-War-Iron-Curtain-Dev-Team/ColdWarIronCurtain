"""Build the Workbench stock screen: one layout, two skins (Workbench 1.x and Workbench 2.x).

Writes, under Cold War Iron Curtain:
  interface/CWIC_Stock_Market_Workbench.gui and .gfx
  common/scripted_guis/CWIC_Stock_Market_Workbench.txt
  common/scripted_effects/CWIC_Stock_Market_Workbench.txt
  gfx/interface/stock_market/workbench/   the window chrome and gadgets of both skins
  gfx/fonts/cwic_topaz_16.fnt, .dds and cwic_topaz_LICENSE.txt
Nothing in them is edited by hand: change the layout or the drawing here and run build_baselines.py.

An element's font is fixed in a .gui file and the two skins need different text colours, so each skin has
its own windows (cwic_stock_wb1*, cwic_stock_wb2*). Both come from the one layout below and bind to the same
click effects as the ledger. The Venture view binds to the venture capital module's effects and triggers.
"""

from __future__ import annotations

import re
import struct
import zlib
from pathlib import Path
from typing import ClassVar

HERE = Path(__file__).resolve().parent
FONT_SOURCE = HERE / "data" / "fonts" / "topaz-unicode"
ART = "gfx/interface/stock_market/workbench"
FONT = "gfx/fonts/cwic_topaz_16"
SKINS = ("wb1", "wb2")

# ----------------------------------------------------------------------------------------------- geometry
SCREEN = (620, 630)             # the stock screen's place in the Finance window
ORIGIN = (5, 78)
BAR_H = 20                      # screen title bar
FRAME = (6, 60, 608, 528)       # the one Workbench window
TITLE_H = 22
CONTENT = (16, 88, 590, 492)    # every view
ICONS_Y = 593
ICON = (44, 32)
ICON_SLOT = 122
ROWS = 6                        # asset rows on a page (cwic_stock_screen_page in the screen's effects)
ROW_H = 20
LIST_W = 568                    # a list row; the scroll gadgets take the rest of the width
KNOB = (12, 20)
KNOB_Y = 38                     # the knob at the top of its track, in the quotes view
GLYPH_W = 8                     # every character of the font is this wide


# ------------------------------------------------------------------------------------------------ raster
class Img:
    """A small RGBA picture. Colours are (r, g, b) or (r, g, b, a)."""

    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 4)
        if fill is not None:
            self.rect(0, 0, w, h, fill)

    def rect(self, x, y, w, h, colour):
        colour = bytes(colour) if len(colour) == 4 else bytes((*colour, 255))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = colour * (x1 - x0)
        for yy in range(y0, y1):
            at = (yy * self.w + x0) * 4
            self.px[at:at + len(row)] = row

    def outline(self, x, y, w, h, colour, t=2):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def bevel(self, x, y, w, h, top_left, bottom_right, t=2):
        self.rect(x, y, w, t, top_left)
        self.rect(x, y, t, h, top_left)
        self.rect(x, y + h - t, w, t, bottom_right)
        self.rect(x + w - t, y, t, h, bottom_right)

    def checker(self, x, y, w, h, a, b):
        """The dither of a 2.x scroll track: cells one pixel wide and two tall."""
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.rect(xx, yy, 1, 1, a if (xx + (yy // 2)) % 2 == 0 else b)

    def blit(self, other, x, y):
        for yy in range(other.h):
            for xx in range(other.w):
                at = (yy * other.w + xx) * 4
                if other.px[at + 3]:
                    self.rect(x + xx, y + yy, 1, 1, other.px[at:at + 4])

    def png(self):
        return png_bytes(self.w, self.h, self.px)


def png_bytes(w, h, rgba):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    raw = b"".join(b"\x00" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def png_pixels(data):
    """Size and pixels of a PNG written by png_bytes, so a check does not depend on the zlib version."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    at, size, packed = 8, None, b""
    while at < len(data):
        length, tag = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + length]
        if tag == b"IHDR":
            size = struct.unpack(">IIBBBBB", body)
        elif tag == b"IDAT":
            packed += body
        at += 12 + length
    if size is None or size[2:] != (8, 6, 0, 0, 0):
        return None
    raw = zlib.decompress(packed)
    w, h = size[:2]
    rows = [raw[y * (w * 4 + 1):(y + 1) * (w * 4 + 1)] for y in range(h)]
    if any(row[:1] != b"\x00" for row in rows):
        return None
    return w, h, b"".join(row[1:] for row in rows)


def dds_bytes(w, h, rgba):
    """An uncompressed A8R8G8B8 texture, the header the mod's own font textures carry."""
    bgra = bytearray(rgba)
    bgra[0::4], bgra[2::4] = rgba[2::4], rgba[0::4]
    header = struct.pack("<4sIIIIIII44x", b"DDS ", 124, 0x100F, h, w, w * 4, 0, 0)
    pixel_format = struct.pack("<IIIIIIII", 32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    return header + pixel_format + struct.pack("<IIIII", 0x1000, 0, 0, 0, 0) + bytes(bgra)


def dxt1_flat(w, h, colour):
    """A one-colour DXT1 texture with the header of the ledger's line textures (graph_line_full_*.dds)."""
    r, g, b = colour
    c565 = (r * 31 + 127) // 255 << 11 | (g * 63 + 127) // 255 << 5 | (b * 31 + 127) // 255
    blocks = ((w + 3) // 4) * ((h + 3) // 4)
    header = struct.pack("<4sIIIIIII44x", b"DDS ", 124, 0x000A1007, h, w, blocks * 8, 1, 1)
    pixel_format = struct.pack("<II4sIIIII", 32, 4, b"DXT1", 0, 0, 0, 0, 0)
    return header + pixel_format + struct.pack("<IIIII", 0x1000, 0, 0, 0, 0) + struct.pack("<HHI", c565, c565, 0) * blocks


# -------------------------------------------------------------------------------------------------- font
CELL = (8, 16)
ASCENT = 14
ATLAS = 256
PITCH = (CELL[0] + 1, CELL[1] + 1)
# Latin-1, the extra characters of Windows-1252 and basic Cyrillic: what the game's own fonts carry.
CODEPOINTS = (list(range(32, 127)) + list(range(160, 256))
              + [8364, 8218, 402, 8222, 8230, 8224, 8225, 710, 8240, 352, 8249, 338, 381, 8216, 8217, 8220,
                 8221, 8226, 8211, 8212, 732, 8482, 353, 8250, 339, 382, 376]
              + list(range(0x400, 0x460)))


def read_bdf(path):
    """Glyphs of a BDF bitmap font as {code point: (width, height, x offset, y offset, rows)}."""
    glyphs, code, box, rows = {}, None, None, None
    for line in path.read_text(encoding="ascii").splitlines():
        word, _, rest = line.partition(" ")
        if word == "ENCODING":
            code = int(rest)
        elif word == "BBX":
            box = tuple(int(n) for n in rest.split())
        elif word == "BITMAP":
            rows = []
        elif word == "ENDCHAR":
            glyphs[code] = (*box, rows)
            rows = None
        elif rows is not None:
            rows.append((int(word, 16), len(word) * 4))
    return glyphs


def glyph_cell(glyph):
    """The set pixels of one glyph inside its 8 x 16 cell."""
    w, h, left, bottom, rows = glyph
    top = ASCENT - (bottom + h)
    return [(left + bit, top + r) for r, (value, bits) in enumerate(rows) for bit in range(w)
            if value >> (bits - 1 - bit) & 1]


def render_font():
    glyphs = read_bdf(FONT_SOURCE / "regular-glyphs.bdf")
    codes = [c for c in CODEPOINTS if c in glyphs]
    per_row = (ATLAS - 1) // PITCH[0]
    if len(codes) > per_row * ((ATLAS - 1) // PITCH[1]):
        raise ValueError("The font atlas is too small for the character set.")
    atlas = Img(ATLAS, ATLAS, (255, 255, 255, 0))       # white everywhere, so a scaled edge has no dark fringe
    lines = [(f'info face="Topaz Unicode KS13" size={CELL[1]} bold=0 italic=0 charset="" unicode=1 stretchH=100 '
             'smooth=0 aa=1 padding=0,0,0,0 spacing=1,1 outline=0'),
             (f"common lineHeight={CELL[1]} base={ASCENT} scaleW={ATLAS} scaleH={ATLAS} pages=1 packed=0 "
             "alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0"),
             f'page id=0 file="{FONT.rsplit("/", 1)[1]}.dds"', f"chars count={len(codes)}"]
    for n, code in enumerate(codes):
        x, y = 1 + n % per_row * PITCH[0], 1 + n // per_row * PITCH[1]
        for px, py in glyph_cell(glyphs[code]):
            if 0 <= px < CELL[0] and 0 <= py < CELL[1]:
                atlas.rect(x + px, y + py, 1, 1, (255, 255, 255, 255))
        lines.append(f"char id={code:<5} x={x:<4} y={y:<4} width={CELL[0]} height={CELL[1]} xoffset=0 yoffset=0 "
                     f"xadvance={CELL[0]} page=0 chnl=15")
    notice = ("The stock market's Workbench screen is set in Topaz Unicode KS13 by Screwtape,\n"
              "https://gitlab.com/Screwtapello/topaz-unicode (cwic_topaz_16.fnt and .dds, built by\n"
              "_tools/stock_market/build_workbench.py from the font's bitmap source). Its notice follows.\n\n"
              + (FONT_SOURCE / "LICENSE").read_text(encoding="ascii").replace("\r\n", "\n"))
    return [(FONT + ".fnt", "\n".join([*lines, ""]).encode("ascii")),
            (FONT + ".dds", dds_bytes(ATLAS, ATLAS, atlas.px)),
            ("gfx/fonts/cwic_topaz_LICENSE.txt", notice.encode("ascii"))]


# ------------------------------------------------------------------------------------------------- skins
CLEAR = (0, 0, 0, 0)


def triangle(img, cx, y, colour, up, steps=3):
    for k in range(steps):
        row = y + 2 * (k if up else steps - 1 - k)
        img.rect(cx - 1 - 2 * k, row, 2 + 4 * k, 2, colour)


RGB = tuple[int, int, int]


class Workbench1:
    """Workbench 1.x: four pens. Blue ground, white ink, black, orange."""

    key = "wb1"
    ground, ink, black, accent = (0, 85, 170), (255, 255, 255), (0, 0, 34), (255, 136, 0)
    line = accent
    # text pens: the font's own colour, then the letters a text may name
    text = 0xffffffff
    # the colours of the heading font and of a chosen button's font. Only black and white: the byte order of
    # a font's colour is not known for certain, and these two read the same in either order.
    head_text, on_text = 0xff000000, 0xff000000
    pens: ClassVar[dict[str, RGB]] = {
        "W": ink, "L": black, "B": ground, "H": accent, "Y": accent, "G": ink, "R": accent, "C": ink,
        "M": accent, "T": ink, "g": ink,
    }
    icon_pens: ClassVar[dict[str, RGB | None]] = {".": None, "w": ink, "k": black, "o": accent, "g": ground}
    icon_flip: ClassVar[dict[str, RGB]] = {".": accent, "w": black, "k": ink, "o": ground, "g": accent}

    def btn(self, w, h):
        img = Img(w, h, self.ground)
        img.outline(0, 0, w, h, self.ink)
        return img

    def btnsel(self, w, h):
        """A chosen button: filled orange with a white edge, its text black."""
        img = Img(w, h, self.accent)
        img.outline(0, 0, w, h, self.ink)
        return img

    def band(self, w, h):
        """Behind a row of column headings: white, like a 1.x title bar, the headings black."""
        return Img(w, h, self.ink)

    def box(self, w, h):
        return self.btn(w, h)

    def row(self, w, h):
        return Img(w, h, self.ground)

    def rowsel(self, w, h):
        return Img(w, h, self.accent)

    def arrow(self, w, h, up):
        img = self.btn(w, h)
        triangle(img, w // 2, h // 2 - 3, self.ink, up)
        return img

    def track(self, w, h):
        return self.btn(w, h)

    def knob(self, w, h):
        return Img(w, h, self.ink)

    def close(self, w, h):
        img = Img(w, h, self.ink)
        img.outline(4, 3, 16, 16, self.ground)
        img.rect(10, 9, 4, 4, self.black)
        return img

    def depth(self, w, h, front):
        img = Img(w, h, self.ink)
        img.rect(0, 0, 2, h, self.ground)
        if front:
            img.rect(5, 3, 14, 9, self.black)
            img.rect(7, 5, 10, 5, self.ink)
            img.rect(9, 6, 16, 12, self.ink)
            img.rect(11, 8, 12, 8, self.black)
        else:
            img.rect(5, 3, 14, 9, self.black)
            img.rect(11, 8, 14, 10, self.black)
            img.rect(13, 10, 10, 6, self.ink)
        return img

    def gad_back(self, w, h):
        return self.depth(w, h, False)

    def gad_toggle(self, w, h):
        return self.depth(w, h, True)

    def patch(self, w, h):
        """The plain part of the drag bar under a window's title."""
        return Img(w, h, self.ink)

    def backdrop(self):
        w, h = SCREEN
        img = Img(w, h, self.ground)
        img.rect(0, 0, w, BAR_H, self.ink)
        img.rect(0, BAR_H, w, 2, self.black)
        x, y, fw, fh = FRAME
        img.rect(x, y, fw, TITLE_H, self.ink)
        for stripe in (6, 14):
            img.rect(x + 26, y + stripe, fw - 26 - 4, 2, self.ground)
        img.rect(x, y + TITLE_H, 4, fh - TITLE_H, self.ink)
        img.rect(x + fw - 4, y + TITLE_H, 4, fh - TITLE_H, self.ink)
        img.rect(x, y + fh - 4, fw, 4, self.ink)
        img.outline(0, 0, w, h, self.black)
        return img

    # the wheel-scrolled lists: the pieces vanilla's right_vertical_slider is made of, in the same sizes
    def sb_bg(self, w, h):
        return self.btn(w, h)

    def sb_slider(self, w, h):
        img = Img(w, h, CLEAR)
        img.rect(2, 0, w - 4, h, self.ink)
        return img

    def sb_track(self, w, h):
        return Img(w, h, CLEAR)

    def sb_up(self, w, h):
        return self.arrow(w, h, True)

    def sb_down(self, w, h):
        return self.arrow(w, h, False)


class Workbench2:
    """Workbench 2.x: grey ground, black ink, white shine, blue fill; raised and recessed edges."""

    key = "wb2"
    ground, ink, shine, accent = (170, 170, 170), (0, 0, 0), (255, 255, 255), (102, 136, 187)
    # an eight-colour screen: white ink is too faint on the grey ground for figures and marks
    # gain and loss darkened so that each reads at a contrast of at least 4.5 to 1 on the grey ground
    mark, gain, loss = (0, 51, 153), (0, 68, 17), (128, 0, 0)
    line = ink
    text = 0xff000000
    head_text, on_text = 0xff000000, 0xffffffff
    # L is the ink on a selected row, which is filled in the dark blue of the marks
    pens: ClassVar[dict[str, RGB]] = {
        "W": shine, "L": shine, "B": ink, "H": mark, "Y": mark, "G": gain, "R": loss, "C": ink,
        "M": loss, "T": ink, "g": (68, 68, 68),
    }
    icon_pens: ClassVar[dict[str, RGB | None]] = {".": None, "w": shine, "k": ink, "o": accent, "g": ground}
    icon_flip: ClassVar[dict[str, RGB]] = {".": accent, "w": ink, "k": shine, "o": ground, "g": accent}

    def raised(self, w, h, fill=None):
        img = Img(w, h, fill or self.ground)
        img.bevel(0, 0, w, h, self.shine, self.ink)
        return img

    def sunk(self, w, h, fill=None):
        img = Img(w, h, fill or self.ground)
        img.bevel(0, 0, w, h, self.ink, self.shine)
        return img

    def btn(self, w, h):
        return self.raised(w, h)

    def btnsel(self, w, h):
        """A chosen button: pressed in, filled dark blue, its text white."""
        return self.sunk(w, h, self.mark)

    def band(self, w, h):
        """Behind a row of column headings: the light blue of a 2.x title bar, the headings black."""
        return Img(w, h, self.accent)

    def box(self, w, h):
        return self.sunk(w, h)

    def row(self, w, h):
        return Img(w, h, self.ground)

    def rowsel(self, w, h):
        return Img(w, h, self.mark)

    def arrow(self, w, h, up):
        img = self.raised(w, h)
        triangle(img, w // 2, h // 2 - 3, self.ink, up)
        return img

    def track(self, w, h):
        img = Img(w, h, self.ground)
        img.checker(2, 2, w - 4, h - 4, self.ground, self.ink)
        img.bevel(0, 0, w, h, self.ink, self.shine)
        return img

    def knob(self, w, h):
        return self.raised(w, h, self.accent)

    def close(self, w, h):
        img = self.raised(w, h, self.accent)
        img.rect(8, 7, 8, 8, self.ink)
        img.rect(10, 9, 4, 4, self.shine)
        return img

    def depth(self, w, h, fill):
        img = self.raised(w, h, fill)
        img.rect(5, 4, 12, 9, self.ink)
        img.rect(7, 6, 8, 5, self.ground)
        img.rect(10, 8, 12, 9, self.ink)
        img.rect(12, 10, 8, 5, self.shine)
        return img

    def zoom(self, w, h, fill):
        img = self.raised(w, h, fill)
        img.rect(5, 4, 17, 13, self.ink)
        img.rect(7, 6, 13, 9, fill)
        img.rect(5, 4, 9, 7, self.ink)
        img.rect(7, 6, 5, 3, self.shine)
        return img

    def gad_back(self, w, h):
        return self.depth(w, h, self.ground)

    def gad_toggle(self, w, h):
        return self.zoom(w, h, self.ground)

    def patch(self, w, h):
        """Nothing: a 2.x drag bar is plain."""
        return Img(w, h, CLEAR)

    def backdrop(self):
        w, h = SCREEN
        img = Img(w, h, self.ground)
        img.rect(0, 0, w, BAR_H, self.shine)
        img.rect(0, BAR_H, w, 2, self.ink)
        x, y, fw, fh = FRAME
        img.rect(x, y, fw, fh, self.accent)
        img.bevel(x, y, fw, fh, self.shine, self.ink)
        img.rect(x + 2, y + TITLE_H - 2, fw - 4, 2, self.ink)
        img.rect(x + 4, y + TITLE_H, fw - 8, fh - TITLE_H - 4, self.ground)
        img.bevel(x + 4, y + TITLE_H, fw - 8, fh - TITLE_H - 4, self.ink, self.shine)
        img.outline(0, 0, w, h, self.ink)
        return img

    def sb_bg(self, w, h):
        return self.track(w, h)

    def sb_slider(self, w, h):
        img = Img(w, h, CLEAR)
        img.blit(self.raised(w - 4, h, self.accent), 2, 0)
        return img

    def sb_track(self, w, h):
        return Img(w, h, CLEAR)

    def sb_up(self, w, h):
        return self.arrow(w, h, True)

    def sb_down(self, w, h):
        return self.arrow(w, h, False)


PAINTERS = {"wb1": Workbench1(), "wb2": Workbench2()}


# ------------------------------------------------------------------------------------------------- icons
# Drawn on a 22 x 16 grid of double pixels. "." is the backdrop; the selected picture swaps every pen for
# its complement, as Workbench shows a selected icon.
ICON_ART = {
    "quotes": [
        "......................",
        ".kkkkkkkkkkkkkkkkkkkk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kwwwwwwwwwwwwwwwoowk.",
        ".kwwwwwwwwwwwwwwoowwk.",
        ".kwwwwoowwwwwwwoowwwk.",
        ".kwwwoooowwwwwoowwwwk.",
        ".kwwoowwoowwwoowwwwwk.",
        ".kwoowwwwoowoowwwwwwk.",
        ".kwowwwwwwooowwwwwwwk.",
        ".kwwwwwwwwwowwwwwwwwk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kkkkkkkkkkkkkkkkkkkk.",
        "........kkkkkk........",
        "......kkkkkkkkkk......",
        "......................",
    ],
    "options": [
        "......................",
        ".kkkkkkkkk..kkkkkkkkk.",
        ".kwwwwwwwk..kwwwwwwwk.",
        ".kwwwoowwk..kwwwwwwwk.",
        ".kwwoooowk..kwkkkkkwk.",
        ".kwoooooow..kwkkkkkwk.",
        ".kwwwoowwk..kwwkkkwwk.",
        ".kwwwoowwk..kwwkkkwwk.",
        ".kwwwoowwk..kwwkkkwwk.",
        ".kwwwoowwk..kwkkkkkkk.",
        ".kwwwoowwk..kwwkkkkwk.",
        ".kwwwoowwk..kwwwkkwwk.",
        ".kwwwwwwwk..kwwwwwwwk.",
        ".kkkkkkkkk..kkkkkkkkk.",
        "......................",
        "......................",
    ],
    "portfolio": [
        "......................",
        "......................",
        ".kkkkkkkkkkkkkkkkkkkk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kwwwwwkkkkkkkkwwwwwk.",
        ".kwwwwwkooooookwwwwwk.",
        ".kwwwwwkkkkkkkkwwwwwk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kkkkkkkkkkkkkkkkkkkk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kwwwwwwkkkkkkwwwwwwk.",
        ".kwwwwwwwwwwwwwwwwwwk.",
        ".kkkkkkkkkkkkkkkkkkkk.",
        "......................",
    ],
    "record": [
        "....kkkkkkkkkkkk......",
        "....kwwwwwwwwwwkk.....",
        "....kwwwwwwwwwwkwk....",
        "....kwooooooowwkkkk...",
        "....kwwwwwwwwwwwwwk...",
        "....kwkkkkkkkkkkkwk...",
        "....kwwwwwwwwwwwwwk...",
        "....kwkkkkkkkkkkkwk...",
        "....kwwwwwwwwwwwwwk...",
        "....kwkkkkkkkkkkkwk...",
        "....kwwwwwwwwwwwwwk...",
        "....kwkkkkkkkwwwwwk...",
        "....kwwwwwwwwwwwwwk...",
        "....kwwwwwwwwwwwwwk...",
        "....kkkkkkkkkkkkkkk...",
        "......................",
    ],
    "venture": [
        "..........kk..........",
        ".........kwwk.........",
        "........kwwwwk........",
        "........kwwwwk........",
        ".......kwwoowwk.......",
        ".......kwwoowwk.......",
        ".......kwwwwwwk.......",
        ".......kwwwwwwk.......",
        "......kkwwwwwwkk......",
        ".....kwkwwwwwwkwk.....",
        "....kwwkwwwwwwkwwk....",
        "....kkkkkkkkkkkkkk....",
        ".........oooo.........",
        "........oooooo........",
        ".........oooo.........",
        "..........oo..........",
    ],
}
VIEWS = ("quotes", "options", "portfolio", "record", "venture")
# The Companies page's status marks, one frame each (cwic_fv_ui_status): up, flat, down, an exit offered,
# a question waiting for the government.
STATUS_ART = (
    ("...k...", "..kok..", ".koook.", "koooook", "...o...", "...o...", "...o..."),
    (".......", ".......", "kkkkkkk", "koooook", "kkkkkkk", ".......", "......."),
    ("...o...", "...o...", "...o...", "koooook", ".koook.", "..kok..", "...k..."),
    ("kkkkkkk", "kwwwwwk", "kwooowk", "kwooowk", "kwooowk", "kwwwwwk", "kkkkkkk"),
    ("..kkk..", ".k...k.", ".....k.", "...kk..", "...k...", ".......", "...k..."),
)
STATUS_FRAME = 14


def status_strip(painter):
    img = Img(STATUS_FRAME * len(STATUS_ART), STATUS_FRAME, CLEAR)
    for frame, art in enumerate(STATUS_ART):
        if len(art) != 7 or any(len(row) != 7 for row in art):
            raise ValueError(f"status mark {frame} is not 7 x 7")
        for y, row in enumerate(art):
            for x, letter in enumerate(row):
                if painter.icon_pens[letter] is not None:
                    img.rect(frame * STATUS_FRAME + 2 * x, 2 * y, 2, 2, painter.icon_pens[letter])
    return img


def icon_picture(painter, name, selected):
    art = ICON_ART[name]
    if len(art) * 2 != ICON[1] or any(len(row) * 2 != ICON[0] for row in art):
        raise ValueError(f"The {name} icon is not {ICON[0] // 2} x {ICON[1] // 2}.")
    pens = painter.icon_flip if selected else painter.icon_pens
    img = Img(*ICON, CLEAR)
    for y, row in enumerate(art):
        for x, letter in enumerate(row):
            if pens[letter] is not None:
                img.rect(2 * x, 2 * y, 2, 2, pens[letter])
    return img


# ------------------------------------------------------------------------------------------------ layout
def text(name, x, y, w, key, h=18, fmt="left", tip=None, visible=None, font=None):
    return {"kind": "text", "name": name, "x": x, "y": y, "w": w, "h": h, "key": key, "fmt": fmt,
            "tip": tip, "visible": visible, "font": font}


def button(name, x, y, w, h, key=None, click=None, shift=None, enabled=None, visible=None, tip=None,
           sprite="btn", shortcut=None, font=None):
    return {"kind": "button", "name": name, "x": x, "y": y, "w": w, "h": h, "key": key, "click": click,
            "shift": shift, "enabled": enabled, "visible": visible, "tip": tip, "sprite": sprite, "shortcut": shortcut,
            "font": font}


def icon(name, x, y, sprite, w=0, h=0, visible=None, prop=None):
    return {"kind": "icon", "name": name, "x": x, "y": y, "w": w, "h": h, "sprite": sprite,
            "visible": visible, "prop": prop}


def toggle(name, x, y, w, h, key, click, when, tip=None):
    """A choice button: plain while another choice holds, filled in the inverse pens while its own does.
    An outline drawn over the plain button was too faint to tell the choice from the others."""
    # NOT = { AND = { ... } }: the game reads NOT with several conditions as "none of them", not "not all"
    return [button(name, x, y, w, h, key, click=click, tip=tip, visible=f"NOT = {{ AND = {{ {when} }} }}"),
            button(name + "_on", x, y, w, h, key, click=click, tip=tip, visible=when, sprite="btnsel", font="inv")]


def heading(name, x, y, w, key, fmt="left"):
    """A column heading: the heading font, which every look sets apart from the figures below it."""
    return text(name, x, y, w, key, fmt=fmt, font="hdr")


def band(name, y, w=590):
    """The filled strip behind a row of column headings."""
    return icon(name + "_band", 0, y, "band", w, 18)


def grid(name, x, y, w, h, slot, array, entry, index=None, across=0):
    return {"kind": "grid", "name": name, "x": x, "y": y, "w": w, "h": h, "slot": slot,
            "array": array, "entry": entry, "index": index, "across": across}


def scroll(name, x, y, w, h, rows):
    """A wheel-scrolled list inside a box: the box, then a clipped window two pixels in."""
    inner = {"kind": "window", "name": name + "_scroll", "x": x + 2, "y": y + 2, "w": w - 4, "h": h - 4,
             "scroll": True, "elements": [dict(rows, x=0, y=0, w=LIST_W, h="100%%")]}
    return [icon(name + "_box", x, y, "box", w, h), inner]


IS = "check_variable = { %s = %s }"
NO_VIEW = ("NOT = { has_country_flag = cwic_stock_screen_history } "
           "NOT = { has_country_flag = cwic_stock_screen_portfolio } "
           "NOT = { has_country_flag = cwic_stock_screen_options } "
           "NOT = { has_country_flag = cwic_stock_screen_venture }")
VC = "has_global_flag = cwic_vc_ui_mounted"
VENTURE = "has_country_flag = cwic_stock_screen_venture"
VC_STRIP_H = 28                 # the Venture view's row of page buttons; its pages fill the view below it
SELECTED_ROW = IS % ("v", "cwic_stock_screen_slot")
# list columns: (x in the row, width)
NAME, QUOTE, CHANGE, HELD, PENDING = (6, 276), (284, 80), (366, 64), (432, 40), (474, 88)
P_LOTS, P_COST, P_VALUE, P_GAIN = (284, 40), (326, 78), (406, 78), (486, 78)
W_CLOSE, W_RETURN = (290, 100), (400, 112)
O_SPEC, O_WKS, O_QTY, O_MARK, O_SELL = (284, 88), (374, 32), (408, 32), (442, 72), (518, 48)
C_STRIKE, C_SPOT, C_CALL, C_BUYC, C_PUT, C_BUYP = (6, 104), (116, 80), (200, 96), (304, 64), (376, 96), (480, 64)
# the Venture view: open deals, the stakes held, the hubs
V_NAME, V_HUB, V_SECTOR, V_STAGE, V_TYPE, V_TICKET = (6, 184), (194, 48), (246, 56), (306, 72), (382, 90), (474, 88)
# the vehicles (Funds) and the companies they hold (Companies; x 4 is the status mark)
F_NAME, F_KIND, F_SINCE, F_PAID, F_CASH = (6, 248), (258, 88), (350, 44), (398, 80), (482, 80)
C_NAME, C_HELD, C_STAGE, C_COST, C_MARK = (24, 176), (204, 112), (320, 72), (396, 80), (480, 84)
U_NAME, U_HOST, U_TIER, U_IPOS = (6, 200), (214, 48), (270, 96), (496, 66)
VC_DEALS = 5                    # deal rows on a page (cwic_vc_page in cwic_vc_build_deal_rows)
VC_FUNDS = 4                    # vehicle rows: the most a host sponsors
VC_COMPANIES = 18               # visible company rows, scroll for the rest
VC_HUBS = 11                    # visible rows, scroll for the remaining regions
TITLE_KEY = re.compile(r'^\s*CWIC_wb_title_(\w+):\d*\s*"(.*)"\s*$', re.MULTILINE)


def title_widths():
    """Each view's window title in pixels, read from the text template so the drag bar follows the wording."""
    template = (HERE / "templates" / "english.yml.in").read_text(encoding="utf-8-sig")
    found = {view: len(re.sub("\u00a7.", "", words)) * GLYPH_W for view, words in TITLE_KEY.findall(template)}
    missing = [view for view in VIEWS if view not in found]
    if missing:
        raise ValueError("No window title in the text template for: " + ", ".join(missing))
    return found


def root_window():
    w, _ = SCREEN
    fx, fy = FRAME[0], FRAME[1]
    els = [
        text("wb_title", 8, 2, 520, "CWIC_wb_screen_title"),
        button("wb_back", w - 58, 0, 28, BAR_H, click="cwic_stock_click_back", tip="CWIC_stock_screen_back_tip",
               sprite="gad_back"),
        button("wb_toggle", w - 30, 0, 28, BAR_H, click="cwic_stock_click_toggle_ui", tip="CWIC_wb_toggle_tip",
               sprite="gad_toggle"),
        text("wb_wire", 8, 23, 604, "CWIC_wb_wire_text"),
        # the dollar conversion is in the schedule line's tooltip: one status line less to read
        text("wb_schedule", 8, 41, 604, "CWIC_stock_screen_schedule", tip="CWIC_wb_schedule_tip"),
        button("wb_close", fx, fy, 24, TITLE_H, click="cwic_stock_click_close", tip="CLOSE", sprite="close",
               shortcut="ESCAPE"),
    ]
    shown = {"quotes": NO_VIEW, "options": "has_country_flag = cwic_stock_screen_options",
             "portfolio": "has_country_flag = cwic_stock_screen_portfolio",
             "record": "has_country_flag = cwic_stock_screen_history",
             "venture": "has_country_flag = cwic_stock_screen_venture"}
    widths = title_widths()
    els += [icon("wb_title_patch_" + view, fx + 26, fy, "patch", widths[view] + 12, TITLE_H, visible=shown[view])
            for view in VIEWS]
    # one glyph of slack: a title exactly as wide as its box would wrap
    els.append(text("wb_window_title", fx + 32, fy + 3, max(widths.values()) + GLYPH_W, "CWIC_wb_window_title"))
    clicks = {"quotes": "trading", "options": "options", "portfolio": "portfolio", "record": "history",
              "venture": "venture"}
    tips = {"quotes": "CWIC_stock_screen_trading", "options": "CWIC_stock_screen_options_tip",
            "portfolio": "CWIC_stock_screen_portfolio", "record": "CWIC_stock_screen_history",
            "venture": "CWIC_wb_ico_venture_tip"}
    for n, view in enumerate(VIEWS):
        x = 5 + n * ICON_SLOT
        gate = VC if view == "venture" else None
        els += [
            button("wb_ico_" + view, x, ICONS_Y, *ICON, click="cwic_stock_click_" + clicks[view],
                   tip=tips[view], sprite="ico_" + view, visible=gate),
            icon("wb_ico_" + view + "_sel", x, ICONS_Y, "ico_" + view + "_sel",
                 visible=f"{gate} {shown[view]}" if gate else shown[view]),
            # the label's box runs to the next icon: a text exactly as wide as its box wraps in the game
            text("wb_ico_" + view + "_label", x + ICON[0] + 4, ICONS_Y + 8, ICON_SLOT - ICON[0] - 4,
                 "CWIC_wb_ico_" + view, visible=gate),
        ]
    return {"suffix": "", "elements": els, "entries": [], "root": True}


def quotes_view():
    list_h = ROWS * ROW_H + 4
    gadget_x = LIST_W + 6
    els = [band("wb_hdr", 0, LIST_W + 4),
           button("wb_filter", 2, 0, 136, 20, "CWIC_ipo_filter", click="cwic_stock_click_filter", tip="CWIC_ipo_filter_tip"),
           button("wb_recent", 142, 0, 138, 20, "CWIC_ipo_recent", click="cwic_stock_click_recent", tip="CWIC_ipo_notice_tip")]
    els += [heading("wb_hdr_" + n, 2 + col[0], 0, col[1], key, fmt=fmt) for n, col, key, fmt in (
        ("quote", QUOTE, "CWIC_wb_col_quote", "right"),
        ("change", CHANGE, "CWIC_wb_col_change", "right"), ("lots", HELD, "CWIC_wb_col_held", "right"),
        ("pending", PENDING, "CWIC_wb_col_pending", "right"))]
    els += [
        icon("wb_rows_box", 0, 20, "box", LIST_W + 4, list_h),
        grid("wb_rows", 2, 22, LIST_W, ROWS * ROW_H, (LIST_W, ROW_H), "cwic_stock_screen_rows", "_quote_row"),
        button("wb_rows_up", gadget_x, 20, 16, 16, click="cwic_stock_click_rows_up",
               shift="cwic_stock_click_rows_page_up", tip="CWIC_stock_rows_up_tip", sprite="arrow_up"),
        icon("wb_rows_track", gadget_x, 36, "track", 16, list_h - 32),
        icon("wb_knob", gadget_x + 2, KNOB_Y, "knob", *KNOB, prop="y = cwic_stock_wb_knob_y"),
        button("wb_rows_down", gadget_x, 20 + list_h - 16, 16, 16, click="cwic_stock_click_rows_down",
               shift="cwic_stock_click_rows_page_down", tip="CWIC_stock_rows_down_tip", sprite="arrow_down"),
        text("wb_selected", 4, 152, 436, "CWIC_wb_selected", tip="CWIC_ipo_detail_tip"),
    ]
    for n, (name, key, span) in enumerate((("year", "CWIC_stock_year", 52), ("five", "CWIC_stock_five", 260),
                                           ("all", "CWIC_stock_all", 0))):
        x = 448 + n * 48
        els += toggle("wb_" + name, x, 150, 44, 22, key, "cwic_stock_click_" + name,
                      IS % ("cwic_stock_chart_span", span))
    points = "check_variable = { cwic_stock_chart_points > 0 }"
    els += [
        icon("wb_chart_box", 0, 178, "box", 528, 112),
        text("wb_axis_top", 532, 180, 56, "CWIC_stock_axis_top", visible=points),
        text("wb_axis_bottom", 532, 270, 56, "CWIC_stock_axis_bottom", visible=points),
        text("wb_chart_empty", 120, 226, 320, "CWIC_stock_chart_empty", visible=f"NOT = {{ {points} }}"),
        # Width 0: a sideways grid without a format starts at the middle of its own width.
        grid("wb_chart", 4, 180, 0, 108, (10, 108), "cwic_stock_chart_offsets", "_chart_segment",
             index="cwic_stock_seg", across=52),
        button("wb_minus", 4, 298, 24, 22, "CWIC_wb_minus", click="cwic_stock_click_minus",
               shift="cwic_stock_click_minus_shift", tip="CWIC_stock_quantity_tip"),
        icon("wb_quantity_box", 30, 298, "box", 44, 22),
        text("wb_quantity", 32, 301, 40, "CWIC_stock_quantity", fmt="center"),
        button("wb_plus", 76, 298, 24, 22, "CWIC_wb_plus", click="cwic_stock_click_plus",
               shift="cwic_stock_click_plus_shift", tip="CWIC_stock_quantity_tip"),
    ]
    for name, x, w, step in (("step1", 110, 28, 1), ("step10", 140, 36, 10), ("step100", 178, 44, 100)):
        els += toggle("wb_" + name, x, 298, w, 22, "CWIC_stock_" + name, "cwic_stock_click_" + name,
                      IS % ("cwic_stock_ticket_step", step))
    els += [
        button("wb_buy", 250, 298, 104, 22, "CWIC_stock_screen_buy", click="cwic_stock_click_buy",
               enabled="cwic_stock_screen_can_buy = yes", tip="CWIC_stock_screen_buy_tip"),
        button("wb_sell", 360, 298, 104, 22, "CWIC_stock_screen_sell", click="cwic_stock_click_sell",
               enabled="cwic_stock_screen_can_sell = yes", tip="CWIC_stock_screen_sell_tip"),
        button("wb_cancel", 470, 298, 116, 22, "CWIC_stock_screen_cancel", click="cwic_stock_click_cancel",
               enabled="has_country_flag = cwic_stock_pending_orders", tip="CWIC_stock_screen_cancel_tip"),
        # one line of what the order pays and returns; its fees and the room under the caps are in the tooltip
        text("wb_ticket", 4, 328, 582, "CWIC_wb_ticket", tip="CWIC_wb_ticket_tip"),
        text("wb_receipt", 4, 352, 582, "CWIC_stock_screen_receipt", h=66),
    ]
    row = {"suffix": "_quote_row", "w": LIST_W, "h": ROW_H, "elements": [
        button("wb_select", 0, 0, LIST_W, ROW_H, click="cwic_stock_click_select", tip="CWIC_stock_screen_select_tt",
               sprite="row"),
        icon("wb_row_sel", 0, 0, "rowsel", LIST_W, ROW_H, visible=SELECTED_ROW),
        text("wb_row_name", NAME[0], 2, NAME[1], "CWIC_wb_row_name"),
        text("wb_row_quote", QUOTE[0], 2, QUOTE[1], "CWIC_wb_row_quote", fmt="right"),
        text("wb_row_change", CHANGE[0], 2, CHANGE[1], "CWIC_wb_row_change", fmt="right"),
        text("wb_row_lots", HELD[0], 2, HELD[1], "CWIC_wb_row_lots", fmt="right"),
        text("wb_row_pending", PENDING[0], 2, PENDING[1], "CWIC_wb_row_pending", fmt="right"),
    ]}
    segment = {"suffix": "_chart_segment", "w": 10, "h": 200, "elements": [
        dict(icon("stock_segment", 0, 0, "line", visible="check_variable = { cwic_stock_chart_samples^cwic_stock_seg > 0 }",
                  prop="y = cwic_stock_chart_offsets^cwic_stock_seg frame = cwic_stock_chart_slopes^cwic_stock_seg"),
             frame=57)]}
    return {"suffix": "_quotes", "visible": NO_VIEW, "elements": els, "entries": [row, segment]}


def options_view():
    els = [
        button("wb_opt_prev", 4, 0, 24, 22, "CWIC_wb_back", click="cwic_stock_click_opt_prev",
               tip="CWIC_opt_asset_prev_tip"),
        text("wb_opt_asset", 32, 3, 372, "CWIC_opt_asset_label", fmt="center"),
        button("wb_opt_next", 408, 0, 24, 22, "CWIC_wb_fwd", click="cwic_stock_click_opt_next",
               tip="CWIC_opt_asset_next_tip"),
    ]
    for name, x, w, weeks in (("4", 4, 40, 4), ("12", 48, 44, 12), ("26", 96, 44, 26)):
        els += toggle("wb_opt_tenor_" + name, x, 28, w, 22, "CWIC_opt_tenor_" + name,
                      "cwic_stock_click_opt_tenor_" + name, IS % ("cwic_opt_screen_tenor", weeks),
                      tip=f"CWIC_opt_tenor_{name}_tip")
    els += [
        text("wb_opt_qty_label", 160, 31, 88, "CWIC_wb_opt_contracts", fmt="right"),
        button("wb_opt_qty_minus", 254, 28, 24, 22, "CWIC_wb_minus", click="cwic_stock_click_opt_qty_minus",
               tip="CWIC_opt_qty_tip"),
        icon("wb_opt_qty_box", 280, 28, "box", 36, 22),
        text("wb_opt_qty", 282, 31, 32, "CWIC_opt_qty_text", fmt="center"),
        button("wb_opt_qty_plus", 318, 28, 24, 22, "CWIC_wb_plus", click="cwic_stock_click_opt_qty_plus",
               tip="CWIC_opt_qty_tip"),
        band("wb_opt_hdr_row", 58),
        heading("wb_opt_hdr_strike", 2 + C_STRIKE[0], 58, C_STRIKE[1], "CWIC_opt_col_strike"),
        heading("wb_opt_hdr_spot", 2 + C_SPOT[0], 58, C_SPOT[1], "CWIC_opt_col_moneyness", fmt="center"),
        heading("wb_opt_hdr_call", 2 + C_CALL[0], 58, C_CALL[1], "CWIC_opt_col_call", fmt="right"),
        heading("wb_opt_hdr_put", 2 + C_PUT[0], 58, C_PUT[1], "CWIC_opt_col_put", fmt="right"),
        icon("wb_opt_chain_box", 0, 78, "box", 590, 5 * 26 + 4),
        grid("wb_opt_chain", 2, 80, 586, 5 * 26, (586, 26), "cwic_opt_chain_strikes", "_opt_chain_row"),
        band("wb_opt_pos_hdr_row", 220),
        heading("wb_opt_pos_hdr_asset", 2 + NAME[0], 220, NAME[1], "CWIC_opt_pos_hdr_asset"),
        heading("wb_opt_pos_hdr_spec", 2 + O_SPEC[0], 220, O_SPEC[1], "CWIC_wb_opt_pos_hdr_spec"),
        heading("wb_opt_pos_hdr_wks", 2 + O_WKS[0], 220, O_WKS[1], "CWIC_opt_pos_hdr_wks", fmt="right"),
        heading("wb_opt_pos_hdr_qty", 2 + O_QTY[0], 220, O_QTY[1], "CWIC_opt_pos_hdr_qty", fmt="right"),
        heading("wb_opt_pos_hdr_mark", 2 + O_MARK[0], 220, O_MARK[1], "CWIC_wb_opt_pos_hdr_mark", fmt="right"),
        *scroll("wb_opt_pos", 0, 240, 590, 5 * 26 + 4,
                grid("wb_opt_pos", 0, 0, 0, 0, (LIST_W, 26), "cwic_opt_asset", "_opt_pos_row")),
        text("wb_opt_pos_empty", 10, 250, 560, "CWIC_opt_pos_empty", h=34,
             visible="NOT = { check_variable = { cwic_opt_asset^num > 0 } }"),
        text("wb_opt_summary", 4, 382, 582, "CWIC_opt_summary", h=34),
        text("wb_opt_receipt", 4, 420, 582, "CWIC_opt_receipt", h=66),
    ]
    can_buy = "cwic_stock_screen_can_buy_opt = yes"
    chain = {"suffix": "_opt_chain_row", "w": 586, "h": 26, "elements": [
        text("wb_chain_strike", C_STRIKE[0], 5, C_STRIKE[1], "CWIC_opt_chain_strike"),
        text("wb_chain_spot", C_SPOT[0], 5, C_SPOT[1], "CWIC_opt_chain_moneyness", fmt="center"),
        text("wb_chain_call", C_CALL[0], 5, C_CALL[1], "CWIC_opt_chain_call", fmt="right"),
        button("wb_buy_call", C_BUYC[0], 2, C_BUYC[1], 22, "CWIC_opt_buy_call", click="cwic_stock_click_opt_buy_call",
               enabled=can_buy, tip="CWIC_opt_buy_call_tip"),
        text("wb_chain_put", C_PUT[0], 5, C_PUT[1], "CWIC_opt_chain_put", fmt="right"),
        button("wb_buy_put", C_BUYP[0], 2, C_BUYP[1], 22, "CWIC_opt_buy_put", click="cwic_stock_click_opt_buy_put",
               enabled=can_buy, tip="CWIC_opt_buy_put_tip"),
    ]}
    held = {"suffix": "_opt_pos_row", "w": LIST_W, "h": 26, "elements": [
        text("wb_pos_asset", NAME[0], 5, NAME[1], "CWIC_opt_pos_asset"),
        text("wb_pos_spec", O_SPEC[0], 5, O_SPEC[1], "CWIC_opt_pos_spec"),
        text("wb_pos_wks", O_WKS[0], 5, O_WKS[1], "CWIC_opt_pos_wks", fmt="right"),
        text("wb_pos_qty", O_QTY[0], 5, O_QTY[1], "CWIC_opt_pos_qty", fmt="right"),
        text("wb_pos_mark", O_MARK[0], 5, O_MARK[1], "CWIC_opt_pos_mark", fmt="right"),
        button("wb_sell_pos", O_SELL[0], 2, O_SELL[1], 22, "CWIC_opt_sell_pos", click="cwic_stock_click_opt_sell_pos",
               enabled="cwic_stock_screen_can_sell_opt = yes", tip="CWIC_opt_sell_pos_tip"),
    ]}
    return {"suffix": "_options", "visible": "has_country_flag = cwic_stock_screen_options", "elements": els,
            "entries": [chain, held]}


def portfolio_view():
    els = [
        text("wb_summary", 4, 0, 582, "CWIC_stock_summary", h=68),
        band("wb_pos_hdr_row", 76),
        heading("wb_pos_hdr_name", 2 + NAME[0], 76, NAME[1], "CWIC_wb_col_holdings"),
        heading("wb_pos_hdr_lots", 2 + P_LOTS[0], 76, P_LOTS[1], "CWIC_wb_col_lots", fmt="right"),
        heading("wb_pos_hdr_cost", 2 + P_COST[0], 76, P_COST[1], "CWIC_wb_col_cost", fmt="right"),
        heading("wb_pos_hdr_value", 2 + P_VALUE[0], 76, P_VALUE[1], "CWIC_wb_col_value", fmt="right"),
        heading("wb_pos_hdr_gain", 2 + P_GAIN[0], 76, P_GAIN[1], "CWIC_wb_col_gain", fmt="right"),
        *scroll("wb_positions", 0, 96, 590, 18 * ROW_H + 4,
                grid("wb_positions", 0, 0, 0, 0, (LIST_W, ROW_H), "cwic_stock_positions", "_position_row")),
        text("wb_positions_note", 4, 468, 582, "CWIC_wb_positions_note"),
    ]
    row = {"suffix": "_position_row", "w": LIST_W, "h": ROW_H, "elements": [
        button("wb_pos_select", 0, 0, LIST_W, ROW_H, click="cwic_stock_click_select",
               tip="CWIC_stock_screen_select_tt", sprite="row"),
        icon("wb_pos_sel", 0, 0, "rowsel", LIST_W, ROW_H, visible=SELECTED_ROW),
        text("wb_position_name", NAME[0], 2, NAME[1], "CWIC_wb_row_name"),
        text("wb_position_lots", P_LOTS[0], 2, P_LOTS[1], "CWIC_wb_row_lots", fmt="right"),
        text("wb_position_cost", P_COST[0], 2, P_COST[1], "CWIC_wb_pos_cost", fmt="right"),
        text("wb_position_value", P_VALUE[0], 2, P_VALUE[1], "CWIC_wb_pos_value", fmt="right"),
        text("wb_position_gain", P_GAIN[0], 2, P_GAIN[1], "CWIC_wb_pos_gain", fmt="right"),
    ]}
    return {"suffix": "_portfolio", "visible": "has_country_flag = cwic_stock_screen_portfolio", "elements": els,
            "entries": [row]}


def record_view():
    some = "check_variable = { global.cwic_stock_history_count > 0 }"
    els = [
        text("wb_week_date", 4, 0, 582, "CWIC_stock_screen_week_date", visible=some),
        text("wb_empty_history", 4, 0, 582, "CWIC_stock_screen_empty_history",
             visible="check_variable = { global.cwic_stock_history_count = 0 }"),
        band("wb_week_hdr_row", 24),
        heading("wb_week_hdr_asset", 2 + NAME[0], 24, NAME[1], "CWIC_wb_col_asset"),
        heading("wb_week_hdr_close", 2 + W_CLOSE[0], 24, W_CLOSE[1], "CWIC_stock_screen_close_header", fmt="right"),
        heading("wb_week_hdr_return", 2 + W_RETURN[0], 24, W_RETURN[1], "CWIC_stock_screen_return_header", fmt="right"),
        *scroll("wb_week", 0, 44, 590, 19 * ROW_H + 4,
                grid("wb_week_rows", 0, 0, 0, 0, (LIST_W, ROW_H), "cwic_stock_screen_closes", "_week_row")),
        button("wb_earlier", 4, 438, 112, 22, "CWIC_stock_history_earlier", click="cwic_stock_click_earlier",
               enabled="check_variable = { cwic_stock_screen_week > 0 }"),
        button("wb_later", 122, 438, 104, 22, "CWIC_stock_history_later", click="cwic_stock_click_later",
               enabled="cwic_stock_screen_has_later_week = yes"),
        button("wb_latest", 232, 438, 112, 22, "CWIC_stock_latest", click="cwic_stock_click_latest"),
    ]
    row = {"suffix": "_week_row", "w": LIST_W, "h": ROW_H, "elements": [
        text("wb_week_asset", NAME[0], 2, NAME[1], "CWIC_stock_screen_week_name"),
        text("wb_week_close", W_CLOSE[0], 2, W_CLOSE[1], "CWIC_stock_screen_week_close", fmt="right"),
        text("wb_week_return", W_RETURN[0], 2, W_RETURN[1], "CWIC_stock_screen_week_return", fmt="right"),
    ]}
    return {"suffix": "_record", "visible": "has_country_flag = cwic_stock_screen_history", "elements": els,
            "entries": [row]}


def venture_view():
    """The venture capital desk: the vehicles the government sponsors, the companies they hold, the questions
    put to the government, the hubs and the record. A government does not deal in shares (the user's ruling
    of 2026-12-16): no page buys, sells or votes. Its clicks and lists are those of the venture module and of
    the vehicles (common/scripted_effects/CWIC_Venture_Capital_Screen.txt, CWIC_Venture_Capital_Vehicles.txt);
    its text keys are written by _tools/venture_capital/build_vc.py and build_vehicles.py."""
    sub_port, sub_hubs = "has_country_flag = cwic_vc_sub_port", "has_country_flag = cwic_vc_sub_hubs"
    sub_board, sub_record = "has_country_flag = cwic_vc_sub_board", "has_country_flag = cwic_vc_sub_record"
    on_deals = " ".join(f"NOT = {{ {test} }}" for test in (sub_port, sub_hubs, sub_board, sub_record))
    els = []
    for name, x, w, when in (("deals", 0, 60, on_deals), ("port", 64, 96, sub_port), ("board", 164, 96, sub_board),
                             ("hubs", 264, 48, sub_hubs), ("record", 316, 64, sub_record)):
        els += toggle("vc_sub_" + name, x, 0, w, 22, "CWIC_fv_sub_" + name, "cwic_vc_click_sub_" + name, when,
                      tip=f"CWIC_fv_sub_{name}_tip")
    els.append(text("vc_hdr_era", 384, 3, 202, "CWIC_vc_hdr_era", fmt="right", tip="CWIC_vc_full_era"))

    # Funds: the vehicles, the chosen one's sums and mandate, the open offers its managers pick from.
    gadget_x = LIST_W + 6
    funds = [band("vc_fv_hdr", 0, LIST_W + 4)]
    funds += [heading("vc_fv_hdr_" + n, 2 + col[0], 0, col[1], key, fmt=fmt) for n, col, key, fmt in (
        ("name", F_NAME, "CWIC_fv_col_vehicle", "left"), ("kind", F_KIND, "CWIC_fv_col_kind", "left"),
        ("since", F_SINCE, "CWIC_fv_col_since", "left"), ("paid", F_PAID, "CWIC_fv_col_paid", "right"),
        ("cash", F_CASH, "CWIC_fv_col_cash", "right"))]
    some = "check_variable = { cwic_fv_ui_list^num > 0 }"
    chosen = f"{some} NOT = {{ check_variable = {{ cwic_fv_sel < 0 }} }}"
    funds += [
        icon("vc_fv_box", 0, 20, "box", LIST_W + 4, VC_FUNDS * ROW_H + 4),
        grid("vc_fv_rows", 2, 22, LIST_W, VC_FUNDS * ROW_H, (LIST_W, ROW_H), "cwic_fv_ui_list", "_vc_fv_row"),
        text("vc_fv_none", 8, 26, 556, "CWIC_fv_none", h=50, visible=f"NOT = {{ {some} }}"),
        icon("vc_fv_detail_box", 0, 110, "box", 590, 64),
        text("vc_fv_sel_1", 8, 114, 574, "CWIC_fv_sel_line_1", visible=chosen),
        text("vc_fv_sel_2", 8, 132, 574, "CWIC_fv_sel_line_2", visible=chosen, tip="CWIC_fv_sel_line_2_tip"),
        text("vc_fv_sel_3", 8, 150, 574, "CWIC_fv_sel_line_3", visible=chosen),
        text("vc_fv_stage_label", 4, 185, 64, "CWIC_fv_stage_label", visible=chosen),
        text("vc_fv_where_label", 300, 185, 56, "CWIC_fv_where_label", visible=chosen),
        text("vc_fv_sector_label", 4, 211, 64, "CWIC_fv_sector_label", visible=chosen),
    ]
    for name, x, w, stage in (("any", 72, 40, 0), ("early", 116, 56, 1), ("later", 176, 96, 2)):
        funds += [dict(b, visible=f"{chosen} {b['visible']}") for b in toggle(
            "vc_fv_stage_" + name, x, 182, w, 22, "CWIC_fv_stage_" + name, f"cwic_fv_click_stage_{stage}",
            IS % ("cwic_fv_draft_stage", stage), tip=f"CWIC_fv_stage_{name}_tip")]
    for name, x, w, where in (("home", 360, 56, 0), ("abroad", 420, 72, 1)):
        funds += [dict(b, visible=f"{chosen} {b['visible']}") for b in toggle(
            "vc_fv_where_" + name, x, 182, w, 22, "CWIC_fv_where_" + name, f"cwic_fv_click_where_{where}",
            IS % ("cwic_fv_draft_abroad", where), tip=f"CWIC_fv_where_{name}_tip")]
    for sector in range(1, 7):
        held = f"OR = {{ {IS % ('cwic_fv_draft_sec_a', sector)} {IS % ('cwic_fv_draft_sec_b', sector)} }}"
        funds += [dict(b, visible=f"{chosen} {b['visible']}") for b in toggle(
            f"vc_fv_sector_{sector}", 72 + (sector - 1) * 84, 208, 80, 22, f"CWIC_fv_sector_{sector}",
            f"cwic_fv_click_sector_{sector}", held, tip=f"CWIC_fv_sector_{sector}_tip")]
    funds += [
        button("vc_fv_apply", 4, 236, 180, 22, "CWIC_fv_apply", click="cwic_fv_click_apply",
               enabled="cwic_fv_can_apply = yes", visible=chosen, tip="CWIC_fv_apply_tip"),
        text("vc_fv_mandate_note", 192, 239, 394, "CWIC_fv_mandate_note", visible=chosen),
        text("vc_fv_next", 4, 266, 582, "CWIC_fv_next_step", h=34),
        band("vc_hdr", 304, LIST_W + 4),
    ]
    funds += [heading("vc_hdr_" + n, 2 + col[0], 304, col[1], key, fmt=fmt) for n, col, key, fmt in (
        ("deal", V_NAME, "CWIC_fv_col_offer", "left"), ("hub", V_HUB, "CWIC_vc_col_hub", "left"),
        ("sec", V_SECTOR, "CWIC_vc_col_sec", "left"), ("stg", V_STAGE, "CWIC_vc_col_stg", "left"),
        ("tkt", V_TICKET, "CWIC_fv_col_price", "right"))]
    list_h = VC_DEALS * ROW_H + 4
    funds += [
        icon("vc_deals_box", 0, 324, "box", LIST_W + 4, list_h),
        grid("vc_deal_rows", 2, 326, LIST_W, VC_DEALS * ROW_H, (LIST_W, ROW_H), "cwic_vc_ui_deal_slots", "_vc_deal_row"),
        # no track between the arrows: the module keeps no knob position, and each arrow shows only when it can move
        button("vc_rows_up", gadget_x, 324, 16, 16, click="cwic_vc_click_rows_up", sprite="arrow_up",
               visible="check_variable = { cwic_vc_screen_top > 0 }"),
        button("vc_rows_down", gadget_x, 324 + list_h - 16, 16, 16, click="cwic_vc_click_rows_down",
               sprite="arrow_down", visible="check_variable = { cwic_vc_rows_below > 0 }"),
        text("vc_fv_offers_note", 4, 436, 582, "CWIC_ipo_funds", tip="CWIC_fv_offers_note"),
    ]
    vehicle = {"suffix": "_vc_fv_row", "w": LIST_W, "h": ROW_H, "elements": [
        button("vc_fv_select", 0, 0, LIST_W, ROW_H, click="cwic_fv_click_select", sprite="row", tip="CWIC_fv_select_tip"),
        icon("vc_fv_row_sel", 0, 0, "rowsel", LIST_W, ROW_H, visible=IS % ("v", "cwic_fv_sel")),
        text("vc_fv_row_name", F_NAME[0], 2, F_NAME[1], "CWIC_fv_row_name"),
        text("vc_fv_row_kind", F_KIND[0], 2, F_KIND[1], "CWIC_fv_row_kind"),
        text("vc_fv_row_since", F_SINCE[0], 2, F_SINCE[1], "CWIC_fv_row_since"),
        text("vc_fv_row_paid", F_PAID[0], 2, F_PAID[1], "CWIC_fv_row_paid", fmt="right"),
        text("vc_fv_row_cash", F_CASH[0], 2, F_CASH[1], "CWIC_fv_row_cash", fmt="right"),
    ]}
    deal = {"suffix": "_vc_deal_row", "w": LIST_W, "h": ROW_H, "elements": [
        # read only: no row is chosen here, so the name is always plain
        text("vc_row_name", V_NAME[0], 2, V_NAME[1], "CWIC_vc_row_regular"),
        text("vc_row_hub", V_HUB[0], 2, V_HUB[1], "CWIC_vc_row_hub_plain"),
        text("vc_row_sec", V_SECTOR[0], 2, V_SECTOR[1], "CWIC_vc_row_sec_plain"),
        text("vc_row_stg", V_STAGE[0], 2, V_STAGE[1], "CWIC_vc_row_stg_plain"),
        text("vc_row_usd", V_TICKET[0], 2, V_TICKET[1], "CWIC_vc_row_usd_plain", fmt="right"),
    ]}

    # Companies: every stake, with who holds it and a mark for how it stands.
    port = [
        text("vc_port_summary", 4, 0, 582, "CWIC_fv_co_summary", h=34),
        band("vc_port_hdr_row", 42),
        heading("vc_port_hdr_name", 2 + C_NAME[0], 42, C_NAME[1], "CWIC_vc_col_startup"),
        heading("vc_port_hdr_held", 2 + C_HELD[0], 42, C_HELD[1], "CWIC_fv_col_held"),
        heading("vc_port_hdr_stage", 2 + C_STAGE[0], 42, C_STAGE[1], "CWIC_vc_col_stg"),
        heading("vc_port_hdr_cost", 2 + C_COST[0], 42, C_COST[1], "CWIC_vc_col_cost", fmt="right"),
        heading("vc_port_hdr_mark", 2 + C_MARK[0], 42, C_MARK[1], "CWIC_vc_col_mark", fmt="right"),
        *scroll("vc_port", 0, 62, 590, VC_COMPANIES * ROW_H + 4,
                grid("vc_pos_rows", 0, 0, 0, 0, (LIST_W, ROW_H), "cwic_vc_pos_deal_id", "_vc_pos_row")),
        text("vc_port_empty", 10, 72, 560, "CWIC_fv_co_empty", h=50,
             visible="NOT = { check_variable = { cwic_vc_pos_deal_id^num > 0 } }"),
        text("vc_port_legend", 4, 436, 582, "CWIC_fv_co_legend", tip="CWIC_fv_co_legend_tip"),
    ]
    held = {"suffix": "_vc_pos_row", "w": LIST_W, "h": ROW_H, "elements": [
        icon("vc_pos_status", 4, 3, "status", prop="frame = cwic_fv_ui_status^i"),
        text("vc_pos_name", C_NAME[0], 2, C_NAME[1], "CWIC_vc_pos_name", tip="CWIC_ipo_firm"),
        text("vc_pos_held", C_HELD[0], 2, C_HELD[1], "CWIC_fv_pos_held"),
        text("vc_pos_stage", C_STAGE[0], 2, C_STAGE[1], "CWIC_vc_pos_stage"),
        text("vc_pos_cost", C_COST[0], 2, C_COST[1], "CWIC_vc_pos_cost", fmt="right"),
        text("vc_pos_mark", C_MARK[0], 2, C_MARK[1], "CWIC_vc_pos_mark", fmt="right"),
    ]}

    # Decisions: the one question the government is asked, with its two answers and what each does.
    asked = "has_country_flag = cwic_fv_ask_open check_variable = { cwic_fv_ask > 0 }"
    board = [
        text("vc_dec_none", 4, 4, 582, "CWIC_fv_dec_none", h=86, visible=f"NOT = {{ AND = {{ {asked} }} }}"),
        text("vc_dec_title", 4, 4, 582, "CWIC_fv_dec_title", visible=asked),
        icon("vc_dec_box", 0, 28, "box", 590, 150, visible=asked),
        text("vc_dec_body", 8, 34, 574, "CWIC_fv_dec_body", h=138, visible=asked),
        button("vc_dec_a", 4, 190, 280, 24, "CWIC_fv_dec_a", click="cwic_fv_click_answer_a", visible=asked,
               enabled="cwic_fv_can_answer_a = yes"),
        text("vc_dec_a_tt", 4, 218, 582, "CWIC_fv_dec_a_tt", h=34, visible=asked),
        button("vc_dec_b", 4, 258, 280, 24, "CWIC_fv_dec_b", click="cwic_fv_click_answer_b", visible=asked),
        text("vc_dec_b_tt", 4, 286, 582, "CWIC_fv_dec_b_tt", h=34, visible=asked),
        text("vc_dec_default", 4, 330, 582, "CWIC_fv_dec_default", h=34, visible=asked),
        text("vc_dec_window", 4, 370, 582, "CWIC_ipo_ask", h=42,
             visible=asked + " check_variable = { cwic_fv_ask = 2 }"),
        text("vc_dec_more", 4, 420, 582, "CWIC_fv_dec_more", h=34),
    ]

    hubs = [
        text("vc_hubs_hdr", 4, 0, 582, "CWIC_vc_hubs_hdr"),
        band("vc_hubs_hdr_row", 22),
        heading("vc_hubs_hdr_name", 2 + U_NAME[0], 22, U_NAME[1], "CWIC_vc_col_region"),
        heading("vc_hubs_hdr_host", 2 + U_HOST[0], 22, U_HOST[1], "CWIC_vc_col_host"),
        heading("vc_hubs_hdr_tier", 2 + U_TIER[0], 22, U_TIER[1], "CWIC_vc_col_tier"),
        heading("vc_hubs_hdr_venue", 370, 22, 124, "CWIC_ipo_venue"),
        heading("vc_hubs_hdr_ipos", 2 + U_IPOS[0], 22, U_IPOS[1], "CWIC_vc_col_ipos", fmt="right"),
        *scroll("vc_hubs", 0, 42, 590, VC_HUBS * ROW_H + 4,
                grid("vc_hub_rows", 0, 0, 0, 0, (LIST_W, ROW_H), "cwic_vc_ui_hubs", "_vc_hub_row")),
        icon("vc_macro_frame", 0, 274, "box", 590, 94),
        text("vc_macro_box", 8, 280, 574, "CWIC_vc_macro_box", h=82),
    ]
    hub = {"suffix": "_vc_hub_row", "w": LIST_W, "h": ROW_H, "elements": [
        text("vc_hub_name", U_NAME[0], 2, U_NAME[1], "CWIC_vc_hub_row_name"),
        text("vc_hub_code", U_HOST[0], 2, U_HOST[1], "CWIC_vc_hub_row_code"),
        text("vc_hub_tier", U_TIER[0], 2, U_TIER[1], "CWIC_vc_hub_row_tier"),
        text("vc_hub_exchange", 368, 2, 124, "CWIC_ipo_hub", tip="CWIC_ipo_markets_tip"),
        text("vc_hub_ipos", U_IPOS[0], 2, U_IPOS[1], "CWIC_vc_hub_row_ipos", fmt="right"),
    ]}

    record = [
        text("vc_record_summary", 4, 2, 582, "CWIC_vc_record_summary", h=36),
        band("vc_record_cols", 48),
        heading("vc_record_cols", 6, 48, 582, "CWIC_vc_record_cols"),
        *scroll("vc_archive", 0, 72, 590, 340,
                grid("vc_archive_rows", 0, 0, 0, 0, (LIST_W, 24), "cwic_vc_record_id", "_vc_archive_row")),
        text("vc_record_note", 4, 420, 582, "CWIC_vc_record_note")]
    archive = {"suffix": "_vc_archive_row", "w": LIST_W, "h": 24, "elements": [
        text("vc_hist_" + name, x, 3, w, "CWIC_vc_hist_" + name, fmt=align)
        for name, x, w, align in (("year", 4, 46, "left"), ("name", 52, 190, "left"),
                                  ("type", 252, 110, "left"), ("mult", 364, 76, "right"),
                                  ("gain", 442, 122, "right"))]}
    # Retain the name and full numeric columns. Keep the exit type on the link.
    archive["elements"][2]["visible"] = "NOT = { check_variable = { cwic_ip_record^i > 8 } }"
    archive["elements"].append(button("vc_trade", 252, 1, 110, 22, "CWIC_ipo_link", click="cwic_vc_click_exchange",
                                      visible="check_variable = { cwic_ip_record^i > 8 }", tip="CWIC_ipo_link_tip"))
    # The game shows or hides a scripted window, not a window nested in one: a nested page's _visible
    # trigger is never read and every page is drawn at once. So the row of page buttons and each page
    # are windows of their own, like the other views.
    x, y, w, h = CONTENT
    strip = {"suffix": "_venture", "visible": VENTURE, "at": (x, y, w, VC_STRIP_H), "elements": els, "entries": []}
    pages = (("deals", on_deals, funds, [vehicle, deal]), ("port", sub_port, port, [held]), ("hubs", sub_hubs, hubs, [hub]),
             ("board", sub_board, board, []), ("record", sub_record, record, [archive]))
    return [strip, *({"suffix": "_venture_" + name, "visible": f"{VENTURE} {when}",
                      "at": (x, y + VC_STRIP_H, w, h - VC_STRIP_H), "elements": elements, "entries": entries}
                     for name, when, elements, entries in pages)]


def windows():
    return [root_window(), quotes_view(), options_view(), portfolio_view(), record_view(), *venture_view()]


def walk(elements):
    for el in elements:
        yield el
        if el["kind"] == "window":
            yield from walk(el["elements"])


# ----------------------------------------------------------------------------------------------- sprites
FIXED = {"close": (24, TITLE_H), "gad_back": (28, BAR_H), "gad_toggle": (28, BAR_H), "arrow_up": (16, 16),
         "arrow_down": (16, 16), "knob": KNOB, "status": (STATUS_FRAME * len(STATUS_ART), STATUS_FRAME)}
SCROLLBAR = {"sb_bg": (18, 156), "sb_slider": (16, 16), "sb_track": (12, 12), "sb_up": (16, 16),
             "sb_down": (16, 16)}


def sprite_name(skin, el):
    kind = el["sprite"]
    if kind in FIXED or kind.startswith("ico_") or kind == "line":
        return f"GFX_cwic_{skin}_{kind}"
    return f"GFX_cwic_{skin}_{kind}_{el['w']}x{el['h']}"


def needed_sprites():
    """Every (kind, width, height) the layout draws, in a fixed order."""
    found = {}
    for window in windows():
        for part in (window, *window["entries"]):
            for el in walk(part["elements"]):
                if el["kind"] in ("button", "icon") and el["sprite"] != "line":
                    kind = el["sprite"]
                    size = FIXED.get(kind) or (ICON if kind.startswith("ico_") else (el["w"], el["h"]))
                    found[sprite_name("", el)[len("GFX_cwic__"):]] = (kind, *size)
    return found


def draw(painter, kind, w, h):
    if kind.startswith("ico_"):
        name = kind[4:]
        return icon_picture(painter, name[:-4], True) if name.endswith("_sel") else icon_picture(painter, name, False)
    if kind in ("arrow_up", "arrow_down"):
        return painter.arrow(w, h, kind == "arrow_up")
    if kind == "status":
        return status_strip(painter)
    return getattr(painter, kind)(w, h)


def render_art():
    files = []
    for skin in SKINS:
        painter = PAINTERS[skin]
        pictures = {"backdrop": painter.backdrop()}
        for name, (kind, w, h) in needed_sprites().items():
            pictures[name] = draw(painter, kind, w, h)
        for kind, size in SCROLLBAR.items():
            pictures[kind] = getattr(painter, kind)(*size)
        files += [(f"{ART}/{skin}_{name}.png", img.png()) for name, img in sorted(pictures.items())]
        files.append((f"{ART}/{skin}_line.dds", dxt1_flat(10, 200, painter.line)))
    return files


def render_gfx():
    out = ["# The Workbench stock screen's fonts and sprites. Written by _tools/stock_market/build_workbench.py.",
           "bitmapfonts = {"]
    for skin in SKINS:
        painter = PAINTERS[skin]
        for variant, colour in FONT_VARIANTS(painter):
            out += ["\tbitmapfont = {", f'\t\tname = "cwic_{skin}_16{variant}"', f'\t\tpath = "{FONT}"',
                    f"\t\tcolor = 0x{colour:08x}", "\t\ttextcolors = {"]
            out += [f"\t\t\t{letter} = {{ {r} {g} {b} }}" for letter, (r, g, b) in painter.pens.items()]
            out += ["\t\t}", "\t}"]
    out += ["}", "", "spriteTypes = {"]
    for skin in SKINS:
        out += ["\tspriteType = {", f'\t\tname = "GFX_cwic_{skin}_backdrop"',
                f'\t\ttextureFile = "{ART}/{skin}_backdrop.png"', "\t}"]
        for name, (kind, _, _) in needed_sprites().items():
            out += ["\tspriteType = {", f'\t\tname = "GFX_cwic_{skin}_{name}"',
                    f'\t\ttextureFile = "{ART}/{skin}_{name}.png"']
            if kind in ("btn", "btnsel", "row", "close", "gad_back", "gad_toggle", "arrow_up", "arrow_down") \
                    or (kind.startswith("ico_") and not kind.endswith("_sel")):
                out.append('\t\teffectFile = "gfx/FX/buttonstate.lua"')
            if kind == "status":
                out.append(f"\t\tnoOfFrames = {len(STATUS_ART)}")
            out.append("\t}")
        for kind, (w, h) in SCROLLBAR.items():
            if kind in ("sb_bg", "sb_track"):
                border = "x = 0 y = 52" if kind == "sb_bg" else "x = 4 y = 4"
                out += ["\tcorneredTileSpriteType = {", f'\t\tname = "GFX_cwic_{skin}_{kind}"',
                        f"\t\tsize = {{ x = {w} y = {h} }}", f'\t\ttextureFile = "{ART}/{skin}_{kind}.png"',
                        f"\t\tborderSize = {{ {border} }}"]
                out += ["\t\ttilingCenter = yes"] if kind == "sb_bg" else []
                out.append("\t}")
            else:
                out += ["\tspriteType = {", f'\t\tname = "GFX_cwic_{skin}_{kind}"',
                        f'\t\ttextureFile = "{ART}/{skin}_{kind}.png"', "\t}"]
        # the chart's line: the ledger's line sprite in this skin's pen
        out += ["\tprogressbartype = {", f'\t\tname = "GFX_cwic_{skin}_line"',
                f'\t\ttextureFile1 = "{ART}/{skin}_line.dds"',
                '\t\ttextureFile2 = "gfx/interface/line_graph/graph_line_empty.dds"',
                "\t\tsize = { x = 10 y = 200 }", '\t\teffectFile = "gfx/FX/line_graph.lua"', "\t\thorizontal = yes",
                "\t}"]
    return "\n".join([*out, "}", ""])


def FONT_VARIANTS(painter):
    """The fonts of a skin: its plain font, the heading font and the font of a chosen button."""
    return (("", painter.text), ("_hdr", painter.head_text), ("_inv", painter.on_text))


# --------------------------------------------------------------------------------------------------- gui
def block(kind, lines, depth):
    pad = "\t" * depth
    return [pad + kind + " = {", *[pad + "\t" + line for line in lines], pad + "}"]


def element(skin, el, depth):
    at = f"position = {{ x = {el['x']} y = {el['y']} }}"
    font = f"cwic_{skin}_16" + (f"_{el['font']}" if el.get("font") else "")
    kind = el["kind"]
    if kind == "text":
        lines = [f'name = "{el["name"]}"', at, f'font = "{font}"', f'text = "{el["key"]}"',
                 f"maxWidth = {el['w']}", f"maxHeight = {el['h']}", f"format = {el['fmt']}"]
        lines.append(f'pdx_tooltip = "{el["tip"]}"' if el["tip"] else "alwaystransparent = yes")
        return block("instantTextboxType", lines, depth)
    if kind == "button":
        lines = [f'name = "{el["name"]}"', at, f'spriteType = "{sprite_name(skin, el)}"']
        if el["key"]:
            lines += [f'buttonFont = "{font}"', f'buttonText = "{el["key"]}"']
        lines.append("clicksound = click_default")
        if el["shortcut"]:
            lines.append(f'shortcut = "{el["shortcut"]}"')
        if el["tip"]:
            lines.append(f'pdx_tooltip = "{el["tip"]}"')
        return block("buttonType", lines, depth)
    if kind == "icon":
        lines = [f'name = "{el["name"]}"', at, f'spriteType = "{sprite_name(skin, el)}"']
        if "frame" in el:
            lines.append(f"frame = {el['frame']}")
        return block("iconType", [*lines, "alwaystransparent = yes"], depth)
    if kind == "grid":
        lines = [f'name = "{el["name"]}"', at, f"size = {{ width = {el['w']} height = {el['h']} }}",
                 f"slotsize = {{ width = {el['slot'][0]} height = {el['slot'][1]} }}"]
        lines += ([f"max_slots_horizontal = {el['across']}", "add_horizontal = yes"] if el["across"]
                  else ["max_slots_horizontal = 1", 'format = "UPPER_LEFT"'])
        return block("gridboxtype", lines, depth)
    lines = [f'name = "{el["name"]}"', at, f"size = {{ width = {el['w']} height = {el['h']} }}"]
    if el["scroll"]:
        lines += ["clipping = yes", f'verticalScrollbar = "cwic_{skin}_vertical_slider"',
                  f"scroll_wheel_factor = {el['elements'][0]['slot'][1]}"]
    for child in el["elements"]:
        lines += element(skin, child, 0)
    return block("containerWindowType", lines, depth)


def scrollbar(skin):
    """Vanilla's right_vertical_slider with this skin's sprites."""
    g = f"GFX_cwic_{skin}_sb_"
    return block("extendedScrollbarType", [
        f'name = "cwic_{skin}_vertical_slider"', "position = { x = -5 y = 0 }", "size = { width = 18 height = 18 }",
        "startValue = 0", "orientation = upper_right", "origo = upper_right", "smooth_scrolling = 0.25",
        *block("background", ['name = "Background"', f'quadTextureSprite = "{g}bg"'], 0),
        *block("slider", ['name = "Slider"', f'quadTextureSprite = "{g}slider"', "position = { x = -2 y = -2 }"], 0),
        *block("track", ['name = "Track"', f'quadTextureSprite = "{g}track"', "position = { x = 3 y = 0 }",
                         "alwaystransparent = yes"], 0),
        *block("decreaseButton", ['name = "Decrease"', f'quadTextureSprite = "{g}up"', "position = { x = 2 y = 3 }"], 0),
        *block("increaseButton", ['name = "Increase"', f'quadTextureSprite = "{g}down"',
                                  "position = { x = -17 y = -19 }"], 0),
    ], 1)


def render_gui():
    x, y, width, height = CONTENT
    out = ["# The Workbench stock screen, in two skins: cwic_stock_wb1 (Workbench 1.x) and cwic_stock_wb2",
           "# (Workbench 2.x). Written by _tools/stock_market/build_workbench.py from one layout; the two differ",
           f"# only in fonts and sprites. Every view sits at x = {x}, y = {y}, {width} x {height} inside its skin's window.",
           "# The Venture view (elements vc_*) shows on country flag cwic_stock_screen_venture; its icon stays",
           "# hidden until the venture capital module sets global flag cwic_vc_ui_mounted. It is a row of page",
           f"# buttons ({VC_STRIP_H} high) and one window for each page below it, because a window nested in a",
           "# scripted window cannot be shown or hidden on its own.",
           "guiTypes = {"]
    for skin in SKINS:
        out += scrollbar(skin)
        for window in windows():
            name = f"cwic_stock_{skin}{window['suffix']}"
            left, top, w, h = (*ORIGIN, *SCREEN) if window.get("root") else window.get("at", CONTENT)
            head = [f'name = "{name}"', f"position = {{ x = {left} y = {top} }}",
                    f"size = {{ width = {w} height = {h} }}"]
            if window.get("root"):
                head += block("background", ['name = "Background"',
                                             f'quadTextureSprite = "GFX_cwic_{skin}_backdrop"'], 0)
            for el in window["elements"]:
                head += element(skin, el, 0)
            out += block("containerWindowType", head, 1)
            for entry in window["entries"]:
                lines = [f'name = "cwic_stock_{skin}{entry["suffix"]}"', "position = { x = 0 y = 0 }",
                         f"size = {{ width = {entry['w']} height = {entry['h']} }}"]
                for el in entry["elements"]:
                    lines += element(skin, el, 0)
                out += block("containerWindowType", lines, 1)
    return "\n".join([*out, "}", ""])


def render_scripted_gui():
    out = ["# The Workbench stock screen's two skins. Written by _tools/stock_market/build_workbench.py.",
           "# Read after CWIC_Stock_Market_Screen.txt; each skin's window comes before its views.", "scripted_gui = {"]
    for skin in SKINS:
        for window in windows():
            name = f"cwic_stock_{skin}{window['suffix']}"
            lines = ["ai_enabled = { always = no }", "context_type = player_context"]
            if window.get("root"):
                lines += [f'window_name = "{name}"',
                          ("visible = { check_variable = { show_finance = 1 } has_country_flag = cwic_stock_screen_open "
                          f"cwic_stock_enabled = yes cwic_stock_look_{skin} = yes }}")]
            else:
                lines += [f'parent_scripted_gui = "cwic_stock_{skin}"', f'window_name = "{name}"',
                          f"visible = {{ {window['visible']} }}"]
            lists, properties, triggers, effects = [], [], [], []
            for part in (window, *window["entries"]):
                for el in walk(part["elements"]):
                    if el["kind"] == "grid":
                        index = f" index = {el['index']}" if el["index"] else ""
                        lists.append(f"{el['name']} = {{ array = {el['array']} change_scope = no{index} "
                                     f"entry_container = cwic_stock_{skin}{el['entry']} }}")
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
    track = ROWS * ROW_H + 4 - 32
    travel = track - 4 - KNOB[1]
    return "\n".join([
        "# Written by _tools/stock_market/build_workbench.py from the Workbench screen's layout.",
        "# The asset list's scroll knob: its place in the track for the page now shown.",
        "cwic_stock_wb_place_knob = {",
        "\tset_variable = { cwic_stock_wb_knob_y = 0 }",
        "\tset_temp_variable = { cwic_stock_wb_hidden = cwic_stock_filtered^num }",
        "\tsubtract_from_temp_variable = { cwic_stock_wb_hidden = cwic_stock_screen_page }",
        "\tif = {",
        "\t\tlimit = { check_variable = { cwic_stock_wb_hidden > 0 } }",
        "\t\tset_variable = { cwic_stock_wb_knob_y = cwic_stock_screen_top }",
        f"\t\tmultiply_variable = {{ cwic_stock_wb_knob_y = {travel} }}",
        "\t\tdivide_variable = { cwic_stock_wb_knob_y = cwic_stock_wb_hidden }",
        "\t\tround_variable = cwic_stock_wb_knob_y",
        "\t}",
        f"\tadd_to_variable = {{ cwic_stock_wb_knob_y = {KNOB_Y} }}",
        "}",
        ""])


def render_workbench(mod):
    """(path, bytes) for every file of the screen. Text is given with LF line ends, as the compiler expects."""
    text_files = [("interface/CWIC_Stock_Market_Workbench.gui", render_gui()),
                  ("interface/CWIC_Stock_Market_Workbench.gfx", render_gfx()),
                  ("common/scripted_guis/CWIC_Stock_Market_Workbench.txt", render_scripted_gui()),
                  ("common/scripted_effects/CWIC_Stock_Market_Workbench.txt", render_effects())]
    files = [(path, content.encode("ascii")) for path, content in text_files] + render_font() + render_art()
    return [(mod / path, content) for path, content in files]
