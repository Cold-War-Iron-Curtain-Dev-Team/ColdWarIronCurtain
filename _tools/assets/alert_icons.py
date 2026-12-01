"""Redraw topbar alert icons that are not in the neon line-art style of the base alerts.

The base alerts are glowing tube outlines (bright 1px edges, a mid-tone core and a soft
shadow) in green (info) or red (warning) on a dark green tile. Later DLC alerts use
painted/greyscale art; this script replaces those frames, keeping each icon's motif.

The tile is the per-pixel median of the frames that are already in style, so it matches
them exactly. Re-running is safe: only the frames listed in GLOBAL/DIPLO are replaced.

    python _tools/assets/alert_icons.py                  # rewrite the DDS strips
    python _tools/assets/alert_icons.py --preview out.png
"""
import argparse
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
ALERTS = MOD / "gfx/interface/alerts"
FW, FH = 47, 42
S = 4  # supersampling for mask drawing

PAL = {
    'green': dict(hi=(140, 251, 198), mid=(96, 172, 134), dim=(38, 66, 50), sh=(52, 92, 72)),
    'red': dict(hi=(255, 138, 140), mid=(189, 97, 96), dim=(70, 42, 38), sh=(110, 56, 54)),
}


# ---------------------------------------------------------------- mask drawing
class Layer:
    """A 1-bit shape drawn at S x resolution in frame coordinates (floats allowed)."""

    def __init__(self):
        self.img = Image.new('L', (FW * S, FH * S), 0)

    def _op(self, fn, sub=False):
        tmp = Image.new('L', self.img.size, 0)
        fn(ImageDraw.Draw(tmp))
        self.img = (ImageChops.subtract if sub else ImageChops.lighter)(self.img, tmp)
        return self

    @staticmethod
    def _p(pts):
        return [(x * S, y * S) for x, y in pts]

    def poly(self, pts, sub=False):
        return self._op(lambda d: d.polygon(self._p(pts), fill=255), sub)

    def rect(self, x0, y0, x1, y1, sub=False):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], sub)

    def ellipse(self, cx, cy, rx, ry=None, sub=False):
        ry = rx if ry is None else ry
        return self._op(lambda d: d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=255), sub)

    def ring(self, cx, cy, r, w=3.0, ry=None):
        ry = r if ry is None else ry
        self.ellipse(cx, cy, r + w / 2, ry + w / 2)
        return self.ellipse(cx, cy, r - w / 2, ry - w / 2, sub=True)

    def line(self, pts, w=3.0, sub=False):
        def f(d):
            p = self._p(pts)
            d.line(p, fill=255, width=int(round(w * S)), joint='curve')
            for x, y in p:  # round caps
                r = w * S / 2
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return self._op(f, sub)

    def arc(self, cx, cy, r, a0, a1, w=3.0, steps=24):
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
        return self.line(pts, w)

    def mask(self):
        small = self.img.resize((FW, FH), Image.BOX)
        return small.point(lambda v: 255 if v >= 128 else 0)


def erode(m):
    """4-neighbour erosion."""
    out = m
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out = ImageChops.darker(out, ImageChops.offset(m, dx, dy))
    return out


def dilate(m):
    out = m
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out = ImageChops.lighter(out, ImageChops.offset(m, dx, dy))
    return out


def combine(layers):
    """Union of layers; each later layer cuts a 1px gap around itself in what is below."""
    acc = Image.new('L', (FW, FH), 0)
    for lay in layers:
        m = lay.mask()
        acc = ImageChops.lighter(ImageChops.subtract(acc, dilate(m)), m)
    return acc


# ---------------------------------------------------------------- primitives
def exclam(x=35):
    """The '!' used by the base alerts: a 4px bar and a dot."""
    return Layer().rect(x, 6, x + 4, 22).rect(x, 25, x + 4, 29)


def crosshair(cx, cy, r, w=3.0, tick=4.0):
    lay = Layer().ring(cx, cy, r, w)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        a = (cx + dx * (r - tick), cy + dy * (r - tick))
        b = (cx + dx * (r + tick), cy + dy * (r + tick))
        lay.line([a, b], w)
    return lay


def gear(cx, cy, r, teeth=8, hole=2.5):
    lay = Layer().ellipse(cx, cy, r)
    for i in range(teeth):
        a = math.radians(360 * i / teeth)
        ca, sa = math.cos(a), math.sin(a)
        hw = 1.6
        pts = []
        for rr, s in ((r - 1, -1), (r + 2.6, -1), (r + 2.6, 1), (r - 1, 1)):
            pts.append((cx + rr * ca - s * hw * sa, cy + rr * sa + s * hw * ca))
        lay.poly(pts)
    return lay.ellipse(cx, cy, hole, sub=True)


def flask(x, y, w=13, h=22):
    """Erlenmeyer flask; (x, y) is the top-left of the neck."""
    cx = x + w / 2
    lay = Layer()
    lay.poly([(cx - 2.5, y), (cx + 2.5, y), (cx + 2.5, y + h * 0.35), (x + w, y + h),
              (x, y + h), (cx - 2.5, y + h * 0.35)])
    lay.poly([(cx - 1, y + 2), (cx + 1, y + 2), (cx + 1, y + h * 0.38), (x + w - 3.2, y + h - 2.2),
              (x + 3.2, y + h - 2.2), (cx - 1, y + h * 0.38)], sub=True)
    lay.rect(cx - 4, y - 1, cx + 4, y + 2)  # lip
    lay.rect(x + 3, y + h * 0.68, x + w - 3, y + h * 0.68 + 1.2)  # liquid line
    return lay


def bank(x0, y0, x1, y1, cols=4):
    """Pillared building like the base 'government' alerts."""
    w = x1 - x0
    lay = Layer()
    lay.poly([(x0, y0 + 6), ((x0 + x1) / 2, y0), (x1, y0 + 6)])
    lay.poly([(x0 + 4, y0 + 5), ((x0 + x1) / 2, y0 + 2.2), (x1 - 4, y0 + 5)], sub=True)
    lay.rect(x0, y0 + 6, x1, y0 + 9)
    gap = (w - 4) / cols
    for i in range(cols):
        cx = x0 + 2 + gap * (i + 0.5)
        lay.rect(cx - 1.5, y0 + 10, cx + 1.5, y1 - 4)
    lay.rect(x0 + 1, y1 - 3, x1 - 1, y1 - 1)
    lay.rect(x0 - 1, y1 - 1, x1 + 1, y1 + 2)
    return lay


def person(cx, top, w=16, h=20):
    lay = Layer().ring(cx, top + 4.5, 4.2, 3)
    body = Layer().poly([(cx - w / 2, top + h), (cx - w / 2, top + 14), (cx - w / 2 + 3, top + 10.5),
                         (cx + w / 2 - 3, top + 10.5), (cx + w / 2, top + 14), (cx + w / 2, top + h)])
    body.poly([(cx - w / 2 + 3, top + h - 3), (cx - w / 2 + 3, top + 14.5), (cx - w / 2 + 4.5, top + 13.5),
               (cx + w / 2 - 4.5, top + 13.5), (cx + w / 2 - 3, top + 14.5), (cx + w / 2 - 3, top + h - 3)], sub=True)
    return [lay, body]


def crate(x0, y0, s, d=5):
    """Wooden crate seen at an angle: front face with cross brace plus top and side faces."""
    lay = Layer()
    lay.rect(x0, y0 + d, x0 + s, y0 + d + s)
    lay.rect(x0 + 3, y0 + d + 3, x0 + s - 3, y0 + d + s - 3, sub=True)
    lay.line([(x0 + 3.5, y0 + d + 3.5), (x0 + s - 3.5, y0 + d + s - 3.5)], 2.6)
    lay.line([(x0 + 0.5, y0 + d + 1), (x0 + d, y0), (x0 + s + d, y0), (x0 + s + d, y0 + s), (x0 + s, y0 + d + s - 1)], 2.6)
    lay.line([(x0 + s, y0 + d + 1), (x0 + s + d - 1, y0 + 1)], 2.2)
    return lay


def rifle(x0, y0, x1, y1):
    """Rifle from butt (x0, y0) to muzzle (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    lay = Layer()
    stock_end = 0.3
    sx, sy = x0 + dx * stock_end, y0 + dy * stock_end
    lay.poly([(x0 + px * 3, y0 + py * 3), (x0 - px * 2, y0 - py * 2), (sx - px * 1.5, sy - py * 1.5), (sx + px * 1.5, sy + py * 1.5)])
    lay.line([(sx, sy), (x1, y1)], 2.6)
    mx, my = x0 + dx * 0.42, y0 + dy * 0.42  # magazine
    lay.poly([(mx + px * 1, my + py * 1), (mx + px * 5.5 + ux * 1.5, my + py * 5.5 + uy * 1.5),
              (mx + px * 5 + ux * 4.5, my + py * 5 + uy * 4.5), (mx + px * 1 + ux * 3.5, my + py * 1 + uy * 3.5)])
    return lay


# ---------------------------------------------------------------- icon designs
def g59():  # special project: gear + flask, warning
    return 'red', [gear(14, 23, 8, teeth=8, hole=3), flask(21, 10, 13, 24), exclam(37)]



def g60():  # raid ready
    return 'green', [crosshair(19, 21, 9.5), Layer().rect(17.5, 19.5, 20.5, 22.5), exclam(37)]


def g62():  # raid warning: megaphone + target
    horn = Layer().poly([(6, 17), (10, 17), (24, 9), (24, 29), (10, 22), (6, 22)])
    horn.poly([(8.6, 19.4), (10.6, 19.4), (21.4, 13.3), (21.4, 24.8), (10.6, 19.8)], sub=True)
    horn.line([(12, 22.5), (14, 29)], 3)
    return 'red', [horn, crosshair(25, 28, 5, w=2.6, tick=2.6), exclam(37)]


def g63():  # scientist available
    return 'green', [flask(6, 12, 12, 22)] + person(26, 11, 15, 23) + [exclam(37)]


def g64():  # raid on government/infrastructure target
    return 'green', [bank(19, 11, 40, 35), crosshair(14, 15, 7, w=2.6, tick=3)]


def g66():  # chevrons + lightning
    chev = Layer()
    for i in range(3):
        y = 9 + i * 8
        chev.line([(8, y), (15, y + 6), (22, y)], 3.2)
    bolt = Layer().poly([(31, 7), (37, 7), (33, 17), (38, 17), (27, 35), (30, 21), (25, 21)])
    bolt.poly([(32.6, 9.3), (34.6, 9.3), (30.4, 19.2), (34, 19.2), (30.6, 25.5), (32, 19.2), (28.6, 19.2)], sub=True)
    return 'green', [chev, bolt]


def g67():  # naval warning: anchor
    a = Layer().ring(18, 9, 3, 2.6)
    a.rect(16.5, 12, 19.5, 32)
    a.rect(11, 15, 25, 18)
    a.arc(18, 21, 11, 15, 165, 3)
    a.poly([(4.5, 23.5), (11, 22), (7.5, 28)])
    a.poly([(31.5, 23.5), (25, 22), (28.5, 28)])
    return 'red', [a, exclam(37)]


def g68():  # army warning: damaged steel helmet
    h = Layer().ellipse(19, 30, 14, 18)
    h.ellipse(19, 30, 11, 15, sub=True)
    h.rect(0, 28, 47, 42, sub=True)
    h.line([(3, 29.5), (35, 29.5)], 3.2)
    h.line([(8, 23.5), (30, 23.5)], 2.4)
    h.line([(18, 12), (22, 16), (18, 19.5), (21, 23)], 1.6, sub=True)
    return 'red', [h, exclam(37)]


def g69():  # front/border: flag with star, dashed line, orders
    flag = Layer().rect(6, 6, 22, 18)
    flag.rect(9, 9, 19, 15, sub=True)
    star = Layer().poly([(14 + 3.6 * math.cos(math.radians(-90 + 36 * i)) * (1 if i % 2 == 0 else 0.45),
                          12 + 3.6 * math.sin(math.radians(-90 + 36 * i)) * (1 if i % 2 == 0 else 0.45))
                         for i in range(10)])
    dash = Layer()
    for i in range(6):
        t0, t1 = i / 6, i / 6 + 0.09
        dash.line([(6 + 35 * t0, 31 - 17 * t0), (6 + 35 * t1, 31 - 17 * t1)], 2.6)
    doc = Layer().rect(24, 24, 41, 36)
    doc.rect(27, 27, 38, 33, sub=True)
    doc.rect(28, 28, 37, 29).rect(28, 30.6, 37, 31.6)
    return 'green', [flag, star, dash, doc]


def d15():  # arms purchase: crate + rifle
    return 'green', [crate(19, 9, 17, 6), rifle(5, 35, 22, 7)]



def d16():  # handshake: two forearms meeting in a clasp
    arms = Layer().line([(3, 35), (13, 23)], 3).line([(44, 35), (34, 23)], 3)
    cuffs = Layer().line([(4, 27), (10, 32)], 2.6).line([(43, 27), (37, 32)], 2.6)
    clasp = Layer().line([(13, 23), (19, 15), (29, 15), (34, 23), (28, 30), (19, 30), (13, 23)], 2.8)
    fingers = Layer()
    for x in (19.5, 23.5, 27.5):
        fingers.line([(x, 19), (x + 1.5, 26)], 2)
    thumb = Layer().line([(29, 15), (25, 11)], 2.4)
    return 'green', [arms, cuffs, clasp, fingers, thumb]


def d17():  # arms embargo: crate crossed out
    sign = Layer().ring(23.5, 21, 14, 3.2)
    slash = Layer().line([(13.6, 11.1), (33.4, 30.9)], 3.2)
    return 'red', [crate(15, 12, 13, 4), sign, slash]


def d18():  # aircraft offer: jet (front view) on a plinth
    jet = Layer().ellipse(23.5, 19, 4, 3.6)
    jet.line([(5, 21), (42, 21)], 3)
    jet.rect(22, 8, 25, 16)
    jet.line([(15, 15), (23.5, 16), (32, 15)], 2.2)
    jet.ring(14, 25, 2, 2).ring(33, 25, 2, 2)
    plinth = Layer().poly([(10, 30), (37, 30), (42, 36), (5, 36)])
    plinth.poly([(11.5, 32), (35.5, 32), (38, 34.6), (9, 34.6)], sub=True)
    return 'green', [jet, plinth]


GLOBAL = {59: g59, 60: g60, 62: g62, 63: g63, 64: g64, 66: g66, 67: g67, 68: g68, 69: g69}
DIPLO = {15: d15, 16: d16, 17: d17, 18: d18}
# (file, designs, mip levels of the shipped texture)
STRIPS = [('global_alert_icons.dds', GLOBAL, 1), ('global_diplorequest_icons.dds', DIPLO, 10)]
TEXCONV = Path(__file__).resolve().parents[2] / '_local/bin/texconv.exe'


# ---------------------------------------------------------------- rendering
def frames(strip):
    return [strip.crop((i * FW, 0, (i + 1) * FW, FH)) for i in range(strip.width // FW)]


def median_tile(frs):
    """Per-pixel median over the in-style frames, ignoring glyph pixels (bright or tinted)."""
    def is_glyph(c):
        r, g, b, a = c
        return g > r + 18 or r > g + 20 or max(r, g, b) > 130
    out = Image.new('RGBA', (FW, FH))
    data = [list(f.get_flattened_data()) for f in frs]
    px = []
    for i in range(FW * FH):
        vals = [d[i] for d in data]
        bg = [c for c in vals if not is_glyph(c)] or vals
        bg.sort(key=lambda c: (c[3], c[0] * 3 + c[1] * 6 + c[2]))
        px.append(bg[len(bg) // 2])
    out.putdata(px)
    return out


def render(tile, colour, layers):
    pal = PAL[colour]
    m = combine(layers)
    e1 = erode(m)
    e2 = erode(e1)
    edge = ImageChops.subtract(m, e1)
    core = ImageChops.subtract(e1, e2)
    shadow = ImageChops.subtract(ImageChops.offset(edge, 1, 1), m)
    glow = edge.filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: int(v * 0.45))
    glow = ImageChops.subtract(glow, m)

    out = tile.copy()
    def paint(mask, rgb):
        out.paste(Image.new('RGBA', (FW, FH), rgb + (255,)), (0, 0), mask)
    # keep the tile alpha: only paint inside the tile body
    paint(glow, pal['hi'])
    paint(shadow, pal['sh'])
    paint(e2, pal['dim'])
    paint(core, pal['mid'])
    paint(edge, pal['hi'])
    out.putalpha(tile.getchannel('A'))
    return out


def build(strip_name, designs):
    strip = Image.open(ALERTS / strip_name).convert('RGBA')
    frs = frames(strip)
    styled = [f for i, f in enumerate(frs) if i not in designs and i < min(designs)]
    tile = median_tile(styled)
    for i, fn in designs.items():
        colour, layers = fn()
        strip.paste(render(tile, colour, layers), (i * FW, 0))
    return strip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview')
    a = ap.parse_args()
    built = [(name, designs, build(name, designs), mips) for name, designs, mips in STRIPS]
    if a.preview:
        Z = 6
        cells = [(s, i) for _, d, s, _ in built for i in d]
        sheet = Image.new('RGBA', (len(cells) * FW * Z, FH * Z * 2), (60, 60, 60, 255))
        for k, (s, i) in enumerate(cells):
            f = s.crop((i * FW, 0, (i + 1) * FW, FH))
            sheet.alpha_composite(f.resize((FW * Z, FH * Z), Image.NEAREST), (k * FW * Z, 0))
            sheet.alpha_composite(f, (k * FW * Z + 8, FH * Z + 8))
        sheet.save(a.preview)
        return
    for name, _, s, mips in built:
        save_dds(s, ALERTS / name, mips)
        print('wrote', ALERTS / name)


def save_dds(img, path, mips):
    """DXT5 with a legacy DX9 header; texconv keeps the original mip count, Pillow writes one level."""
    if not TEXCONV.exists():
        img.save(path, pixel_format='DXT5')
        return
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / (path.stem + '.png')
        img.save(src)
        subprocess.run([str(TEXCONV), '-nologo', '-y', '-dx9', '-f', 'DXT5', '-m', str(mips), '-o', tmp, str(src)],
                       check=True, capture_output=True)
        (Path(tmp) / (path.stem + '.dds')).replace(path)


if __name__ == '__main__':
    main()
